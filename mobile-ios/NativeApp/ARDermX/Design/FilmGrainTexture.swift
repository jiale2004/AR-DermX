import UIKit

/// Tileable fractal noise bitmap approximating SVG `feTurbulence` grain.
enum FilmGrainTexture {
    static let shared: UIImage = makeTile(size: 256, octaves: 4, baseFrequency: 0.9)

    static func makeTile(size: Int, octaves: Int, baseFrequency: Float) -> UIImage {
        var buffer = [Float](repeating: 0, count: size * size)
        var amplitude: Float = 1
        var totalAmplitude: Float = 0

        for octave in 0..<octaves {
            let scale = baseFrequency * pow(2, Float(octave))
            for y in 0..<size {
                for x in 0..<size {
                    let nx = Float(x) / Float(size) * scale * 48
                    let ny = Float(y) / Float(size) * scale * 48
                    let value = hashNoise(nx, ny) * 2 - 1
                    buffer[y * size + x] += value * amplitude
                }
            }
            totalAmplitude += amplitude
            amplitude *= 0.5
        }

        var pixels = [UInt8]()
        pixels.reserveCapacity(size * size)
        for value in buffer {
            let normalized = (value / totalAmplitude + 1) * 0.5
            pixels.append(UInt8(clamping: Int(normalized * 255)))
        }

        let data = Data(pixels)
        guard let provider = CGDataProvider(data: data as CFData),
              let cgImage = CGImage(
                  width: size,
                  height: size,
                  bitsPerComponent: 8,
                  bitsPerPixel: 8,
                  bytesPerRow: size,
                  space: CGColorSpaceCreateDeviceGray(),
                  bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue),
                  provider: provider,
                  decode: nil,
                  shouldInterpolate: true,
                  intent: .defaultIntent
              )
        else {
            return UIImage()
        }

        return UIImage(cgImage: cgImage)
    }

    private static func hashNoise(_ x: Float, _ y: Float) -> Float {
        let value = sin(x * 12.9898 + y * 78.233) * 43758.5453
        return value - floor(value)
    }
}

private extension UInt8 {
    init(clamping value: Int) {
        self = UInt8(Swift.max(0, Swift.min(255, value)))
    }
}
