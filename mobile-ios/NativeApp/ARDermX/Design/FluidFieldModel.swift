import Foundation
import simd

/// Shared uniforms and palette for the fluid Metal backdrop.
enum FluidFieldModel {
    static let motionSpeed: Float = 0.6
    static let deepBlue = SIMD3<Float>(1 / 255, 38 / 255, 150 / 255)
    static let mintGreen = SIMD3<Float>(164 / 255, 226 / 255, 198 / 255)

    /// Layout matches `FluidUniforms` in `FluidBackground.metal` (16-byte `float3` alignment).
    struct Uniforms {
        var time: Float
        var speed: Float
        var resolution: SIMD2<Float>
        var deepBlue: SIMD3<Float>
        var padDeepBlue: Float = 0
        var mint: SIMD3<Float>
        var padMint: Float = 0
    }
}
