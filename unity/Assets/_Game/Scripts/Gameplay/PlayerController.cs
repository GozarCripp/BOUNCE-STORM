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

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            Vector3 before = transform.position;

            if (!UpdateDrag())
                UpdateKeyboard(dt);

            transform.position = Playfield.ClampPlayer(transform.position);
            if (Dragging)
                Velocity = (transform.position - before) / dt;
        }

        bool UpdateDrag()
        {
            var pointer = Pointer.current;
            if (pointer == null || !pointer.press.isPressed)
            {
                Dragging = false;
                return false;
            }

            Vector2 pos = pointer.position.ReadValue();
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
            transform.position = Playfield.ClampPlayer(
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
