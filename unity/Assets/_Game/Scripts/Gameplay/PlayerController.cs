using UnityEngine;
using UnityEngine.InputSystem;

namespace BounceStorm.Gameplay
{
    // Moves the player like the browser version:
    //  - Touch / mouse: drag anywhere. The ship moves by the same amount as the
    //    finger (relative), so the finger never covers her. A full-width swipe
    //    crosses the whole playfield.
    //  - Keyboard (editor testing): WASD or arrows, Shift = focus (slow, precise).
    public class PlayerController : MonoBehaviour
    {
        [Header("Keyboard (browser: 5 and 2.6 game px per frame)")]
        public float MoveSpeed = Playfield.Speed(5f);      // 30 units/s
        public float FocusSpeed = Playfield.Speed(2.6f);   // 15.6 units/s
        [Tooltip("Share of the gap to the target speed closed per 60 fps frame (browser: 0.3).")]
        [Range(0.05f, 1f)] public float Responsiveness = 0.3f;

        [Header("Touch")]
        [Tooltip("Finger travel to ship travel. 1 = a full-width swipe crosses the playfield.")]
        public float DragScale = 1f;

        public Vector3 Velocity { get; private set; }   // world units per second
        public bool Focus { get; private set; }
        public bool Dragging { get; private set; }

        Vector2 _lastPointer;
        bool _pressOnUi;          // this press began on a button: it doesn't steer her

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            Vector3 before = transform.position;

            if (!UpdateDrag())
                UpdateKeyboard(dt);

            Vector3 clamped = ClampToView(transform.position);
            if (!Dragging)
            {
                // Stop pushing into a wall so she doesn't stick there or lean into it.
                if (!Mathf.Approximately(clamped.x, transform.position.x)) Velocity = new Vector3(0f, Velocity.y, Velocity.z);
                if (!Mathf.Approximately(clamped.z, transform.position.z)) Velocity = new Vector3(Velocity.x, Velocity.y, 0f);
            }
            transform.position = clamped;
            if (Dragging)
                Velocity = (transform.position - before) / dt;
        }

        [Header("Screen limits (her whole body stays on screen)")]
        [Tooltip("Half her body width in world units.")]
        public float BodyRadius = 1.4f;
        [Tooltip("Top of her head above the water, in world units.")]
        public float BodyHeight = 8f;
        [Tooltip("Gap between her and the screen edge, as a share of the screen.")]
        [Range(0f, 0.1f)] public float ScreenMargin = 0.01f;

        // Keeps her whole body inside what the camera sees. The camera looks down at an
        // angle, so the screen covers less width near the bottom than near the top; the
        // limits are worked out from the camera every frame, so any phone shape works.
        public Vector3 ClampToView(Vector3 p)
        {
            var cam = Playfield.ViewCamera;
            if (cam == null)
                return Playfield.ClampPlayer(p);

            // Bottom edge: her base on the water. Top edge: the top of her head,
            // and never past the far end of the playfield.
            float minZ = PointOnPlane(cam, new Vector2(0.5f, ScreenMargin), 0f, out var low)
                ? low.z + BodyRadius    // her front edge, not her centre
                : Playfield.PlayerMinZ;
            float maxZ = Playfield.PlayerMaxZ;
            if (PointOnPlane(cam, new Vector2(0.5f, 1f - ScreenMargin), BodyHeight, out var high))
                maxZ = Mathf.Min(maxZ, high.z);
            p.z = Mathf.Clamp(p.z, minZ, Mathf.Max(minZ, maxZ));

            // Sides at this depth, checked at her base and at her head (the head is
            // nearer the camera, where the view is narrower); the tighter one wins.
            float half = HalfWidthAt(cam, p.z, 0f);
            half = Mathf.Min(half, HalfWidthAt(cam, p.z, BodyHeight));
            half = Mathf.Max(0f, half - BodyRadius);
            p.x = Mathf.Clamp(p.x, -half, half);
            return p;
        }

        float HalfWidthAt(Camera cam, float z, float height)
        {
            float vy = cam.WorldToViewportPoint(new Vector3(0f, height, z)).y;
            return PointOnPlane(cam, new Vector2(1f - ScreenMargin, vy), height, out var edge)
                ? Mathf.Abs(edge.x)
                : Playfield.PlayerMaxX;
        }

        static bool PointOnPlane(Camera cam, Vector2 viewport, float height, out Vector3 point)
        {
            Ray ray = cam.ViewportPointToRay(new Vector3(viewport.x, viewport.y, 0f));
            point = default;
            if (ray.direction.y >= -1e-4f) return false;   // looking at the sky, never hits
            float t = (height - ray.origin.y) / ray.direction.y;
            if (t <= 0f) return false;
            point = ray.origin + ray.direction * t;
            return true;
        }

        bool UpdateDrag()
        {
            var pointer = Pointer.current;
            if (pointer == null || !pointer.press.isPressed)
            {
                Dragging = false;
                _pressOnUi = false;
                return false;
            }

            Vector2 pos = pointer.position.ReadValue();
            if (pointer.press.wasPressedThisFrame) _pressOnUi = PointerUi.IsOverUi(pos);
            if (_pressOnUi) return false;
            if (!Dragging)
            {
                Dragging = true;
                _lastPointer = pos;
                return true;
            }

            ApplyDrag(pos - _lastPointer, Screen.width);
            _lastPointer = pos;
            Focus = false;
            return true;
        }

        // Moves the ship by a finger movement in screen pixels (relative drag).
        public void ApplyDrag(Vector2 screenDelta, int screenWidth)
        {
            float unitsPerPixel = Playfield.Width / Mathf.Max(1, screenWidth) * DragScale;
            transform.position = ClampToView(
                transform.position + new Vector3(screenDelta.x, 0f, screenDelta.y) * unitsPerPixel);
        }

        void UpdateKeyboard(float dt)
        {
            var kb = Keyboard.current;
            Vector2 dir = Vector2.zero;
            if (kb != null)
            {
                if (kb.rightArrowKey.isPressed || kb.dKey.isPressed) dir.x += 1;
                if (kb.leftArrowKey.isPressed || kb.aKey.isPressed) dir.x -= 1;
                if (kb.upArrowKey.isPressed || kb.wKey.isPressed) dir.y += 1;
                if (kb.downArrowKey.isPressed || kb.sKey.isPressed) dir.y -= 1;
                Focus = kb.shiftKey.isPressed;
            }
            if (dir.sqrMagnitude > 1f) dir.Normalize();

            float speed = Focus ? FocusSpeed : MoveSpeed;
            Vector3 target = new Vector3(dir.x, 0f, dir.y) * speed;
            // Frame-rate independent version of the browser's v += (target - v) * 0.3 per frame.
            float k = 1f - Mathf.Pow(1f - Responsiveness, dt * Playfield.FrameRate);
            Velocity += (target - Velocity) * k;
            transform.position += Velocity * dt;
        }
    }
}
