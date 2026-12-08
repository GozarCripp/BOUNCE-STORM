using UnityEngine;

namespace BounceStorm.Gameplay
{
    // The playfield in world units, matching the browser version.
    // Browser: 480 x 720 game pixels, 0.1 world units per pixel, origin top-left.
    // Unity:   X = right, Z = up the screen (away from the camera), Y = height above the water.
    //          The field is centred on X = 0; browser (x, y) maps to (x * 0.1 - 24, 36 - y * 0.1).
    public static class Playfield
    {
        public const float UnitsPerGamePixel = 0.1f;
        public const float Width = 48f;              // 480 game pixels
        public const float FrameRate = 60f;          // browser logic ran per 60 fps frame

        // Player limits from the browser: x 20..460, y 60..690 (game pixels).
        public const float PlayerMinX = -22f, PlayerMaxX = 22f;
        public const float PlayerMinZ = -33f, PlayerMaxZ = 30f;

        // Shots are removed once they leave the screen; this is the hard limit where
        // the fog has fully hidden them (browser fog ends 330 units from the camera).
        public const float ShotMaxZ = 260f;

        public static Vector3 FromBrowser(float x, float y, float height = 0f) =>
            new Vector3(x * UnitsPerGamePixel - Width * 0.5f, height, 36f - y * UnitsPerGamePixel);

        // Browser speeds are game pixels per 60 fps frame; this gives world units per second.
        public static float Speed(float gamePixelsPerFrame) => gamePixelsPerFrame * UnitsPerGamePixel * FrameRate;

        public static Vector3 ClampPlayer(Vector3 p) =>
            new Vector3(Mathf.Clamp(p.x, PlayerMinX, PlayerMaxX), p.y, Mathf.Clamp(p.z, PlayerMinZ, PlayerMaxZ));
    }
}
