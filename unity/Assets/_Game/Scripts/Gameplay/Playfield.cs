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

        public const float GameWidth = 480f, GameHeight = 720f;   // browser game pixels
        public const float TopZ = 36f;                             // browser y = 0

        public static Vector3 FromBrowser(float x, float y, float height = 0f) =>
            new Vector3(x * UnitsPerGamePixel - Width * 0.5f, height, TopZ - y * UnitsPerGamePixel);

        // Like FromBrowser, but stretches the space above the playfield (negative y)
        // so it reaches past the top of the screen. A 9:16 screen shows far more above
        // the browser's playfield; without this, enemies spawned there would pop into
        // view mid-screen. Browser y = -30 (where waves start) lands just off the top
        // edge, so enemies swoop in and reach the playfield on the browser's timing.
        public static Vector3 EnemyToWorld(float x, float y, float height)
        {
            Vector3 p = FromBrowser(x, y, height);
            if (y < 0f)
                p.z = TopZ + (-y * UnitsPerGamePixel) * EntryStretch(height);
            return p;
        }

        // How much the area above the playfield is stretched, from the camera's view.
        static float _stretch = -1f;
        static int _stretchFrame = -1;
        static float EntryStretch(float height)
        {
            if (_stretchFrame == Time.frameCount && _stretch > 0f) return _stretch;
            _stretchFrame = Time.frameCount;
            _stretch = 1f;
            var cam = ViewCamera;
            if (cam == null) return _stretch;
            Ray top = cam.ViewportPointToRay(new Vector3(0.5f, 1f, 0f));
            float visibleTopZ = ShotMaxZ;
            if (top.direction.y < -1e-4f)
                visibleTopZ = Mathf.Min(ShotMaxZ, (top.origin + top.direction * ((height - top.origin.y) / top.direction.y)).z);
            const float margin = 4f;   // fully off screen, enemy size included
            _stretch = Mathf.Max(1f, (visibleTopZ + margin - TopZ) / (30f * UnitsPerGamePixel));
            return _stretch;
        }

        // The gameplay camera's view for playfield maths; a replay camera never changes it.
        public static Camera View { get; set; }
        public static Camera ViewCamera => View != null ? View : Camera.main;

        // Browser speeds are game pixels per 60 fps frame; this gives world units per second.
        public static float Speed(float gamePixelsPerFrame) => gamePixelsPerFrame * UnitsPerGamePixel * FrameRate;

        public static Vector3 ClampPlayer(Vector3 p) =>
            new Vector3(Mathf.Clamp(p.x, PlayerMinX, PlayerMaxX), p.y, Mathf.Clamp(p.z, PlayerMinZ, PlayerMaxZ));
    }
}
