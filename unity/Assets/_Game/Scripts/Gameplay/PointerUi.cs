using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

namespace BounceStorm.Gameplay
{
    // Whether a screen point is on a UI button (bomb, pause, mode switch), so a tap there
    // neither steers her nor counts as "tap to retry". Raycasts directly instead of asking
    // the EventSystem about last frame, so it is right on the frame the finger lands.
    public static class PointerUi
    {
        static readonly List<RaycastResult> _hits = new List<RaycastResult>();
        static PointerEventData _data;
        static EventSystem _dataOwner;

        public static bool IsOverUi(Vector2 screenPos)
        {
            var es = EventSystem.current;
            if (es == null) return false;
            if (_dataOwner != es) { _data = new PointerEventData(es); _dataOwner = es; }
            _data.position = screenPos;
            _hits.Clear();
            es.RaycastAll(_data, _hits);
            return _hits.Count > 0;
        }
    }
}
