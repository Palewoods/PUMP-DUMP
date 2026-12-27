using UnityEngine;

namespace PumpDump
{
    public struct Hit
    {
        /// How far along the requested motion, 0..1.
        public float fraction;
        public Vector3 normal, point;
    }

    /// Collision queries against the level (colliders on the World layer). `feet` is the bottom of
    /// an upright capsule.
    public static class World
    {
        public const int Layer = 6;
        public const int Mask = 1 << Layer;

        static CapsuleCollider probe;
        static readonly Collider[] nearby = new Collider[32];

        public static bool CastCapsule(float radius, float height, Vector3 feet, Vector3 motion, out Hit hit)
        {
            hit = default;
            var length = motion.magnitude;
            if (length < 1e-6f) return false;
            var low = feet + Vector3.up * radius;
            var high = feet + Vector3.up * (height - radius);
            if (!Physics.CapsuleCast(low, high, radius, motion / length, out var h, length, Mask, QueryTriggerInteraction.Ignore))
                return false;
            hit = new Hit { fraction = h.distance / length, normal = h.normal, point = h.point };
            return true;
        }

        public static bool CastRay(Vector3 origin, Vector3 motion, out Hit hit)
        {
            hit = default;
            var length = motion.magnitude;
            if (length < 1e-6f) return false;
            if (!Physics.Raycast(origin, motion / length, out var h, length, Mask, QueryTriggerInteraction.Ignore)) return false;
            hit = new Hit { fraction = h.distance / length, normal = h.normal, point = h.point };
            return true;
        }

        /// Nothing solid between two points.
        public static bool Clear(Vector3 from, Vector3 to) => !CastRay(from, to - from, out var hit) || hit.fraction > 0.98f;

        /// The move that leaves the capsule `margin` clear of everything it touches.
        public static Vector3 PushOut(float radius, float height, Vector3 feet, float margin)
        {
            if (probe == null)
            {
                var go = new GameObject("Capsule probe") { hideFlags = HideFlags.HideAndDontSave };
                probe = go.AddComponent<CapsuleCollider>();
                probe.isTrigger = true;
            }
            // Grown by the margin, so "too close" shows up as an overlap.
            probe.radius = radius + margin;
            probe.height = height + 2 * margin;
            var offset = Vector3.zero;
            // Two passes settle a floor and a wall, or a corner.
            for (var pass = 0; pass < 2; pass++)
            {
                var low = feet + offset + Vector3.up * radius;
                var high = feet + offset + Vector3.up * (height - radius);
                var count = Physics.OverlapCapsuleNonAlloc(low, high, radius + margin, nearby, Mask, QueryTriggerInteraction.Ignore);
                if (count == 0) break;
                for (var i = 0; i < count; i++)
                {
                    var other = nearby[i];
                    var centre = feet + offset + Vector3.up * (height * 0.5f);
                    if (Physics.ComputePenetration(probe, centre, Quaternion.identity, other, other.transform.position, other.transform.rotation, out var direction, out var depth))
                        offset += direction * depth;
                }
            }
            return offset;
        }
    }
}
