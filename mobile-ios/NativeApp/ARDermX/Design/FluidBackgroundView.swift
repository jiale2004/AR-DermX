import MetalKit
import SwiftUI
import UIKit

/// Full-screen Metal fluid field matching the web WebGL backdrop.
struct FluidBackgroundView: View {
    var body: some View {
        FluidMetalRepresentable()
            .ignoresSafeArea()
            .accessibilityHidden(true)
    }
}

// MARK: - Metal renderer

private final class FluidMetalRenderer: NSObject, MTKViewDelegate {
    private let commandQueue: MTLCommandQueue
    private let pipeline: MTLRenderPipelineState
    private var startTime = CFAbsoluteTimeGetCurrent()
    private var uniforms = FluidFieldModel.Uniforms(
        time: 0,
        speed: FluidFieldModel.motionSpeed,
        resolution: .zero,
        deepBlue: FluidFieldModel.deepBlue,
        padDeepBlue: 0,
        mint: FluidFieldModel.mintGreen,
        padMint: 0
    )

    init?(mtkView: MTKView) {
        guard let device = MTLCreateSystemDefaultDevice(),
              let queue = device.makeCommandQueue(),
              let library = device.makeDefaultLibrary(),
              let vertex = library.makeFunction(name: "fluidVertex"),
              let fragment = library.makeFunction(name: "fluidFragment")
        else {
            return nil
        }

        self.commandQueue = queue

        let descriptor = MTLRenderPipelineDescriptor()
        descriptor.vertexFunction = vertex
        descriptor.fragmentFunction = fragment
        descriptor.colorAttachments[0].pixelFormat = mtkView.colorPixelFormat

        guard let pipeline = try? device.makeRenderPipelineState(descriptor: descriptor) else {
            return nil
        }
        self.pipeline = pipeline
        super.init()
    }

    func mtkView(_ view: MTKView, drawableSizeWillChange size: CGSize) {
        uniforms.resolution = SIMD2(Float(size.width), Float(size.height))
    }

    func draw(in view: MTKView) {
        guard let drawable = view.currentDrawable,
              let pass = view.currentRenderPassDescriptor,
              let commandBuffer = commandQueue.makeCommandBuffer(),
              let encoder = commandBuffer.makeRenderCommandEncoder(descriptor: pass)
        else {
            return
        }

        if !UIAccessibility.isReduceMotionEnabled {
            let elapsed = Float(CFAbsoluteTimeGetCurrent() - startTime)
            uniforms.time = elapsed
        } else {
            uniforms.time = 0
        }

        uniforms.speed = FluidFieldModel.motionSpeed
        let size = view.drawableSize
        uniforms.resolution = SIMD2(Float(size.width), Float(size.height))
        uniforms.deepBlue = FluidFieldModel.deepBlue
        uniforms.mint = FluidFieldModel.mintGreen

        encoder.setRenderPipelineState(pipeline)
        encoder.setFragmentBytes(
            &uniforms,
            length: MemoryLayout<FluidFieldModel.Uniforms>.stride,
            index: 0
        )
        encoder.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: 6)
        encoder.endEncoding()

        commandBuffer.present(drawable)
        commandBuffer.commit()
    }
}

private struct FluidMetalRepresentable: UIViewRepresentable {
    func makeUIView(context: Context) -> MTKView {
        let view = MTKView()
        view.device = MTLCreateSystemDefaultDevice()
        view.colorPixelFormat = .bgra8Unorm
        view.clearColor = MTLClearColor(
            red: 154 / 255,
            green: 177 / 255,
            blue: 122 / 255,
            alpha: 1
        )
        view.isPaused = false
        view.enableSetNeedsDisplay = false
        view.preferredFramesPerSecond = 30
        view.framebufferOnly = true
        view.isUserInteractionEnabled = false

        if let renderer = FluidMetalRenderer(mtkView: view) {
            view.delegate = renderer
            context.coordinator.renderer = renderer
        }
        return view
    }

    func updateUIView(_ uiView: MTKView, context: Context) {}

    func makeCoordinator() -> Coordinator {
        Coordinator()
    }

    final class Coordinator {
        var renderer: FluidMetalRenderer?
    }
}
