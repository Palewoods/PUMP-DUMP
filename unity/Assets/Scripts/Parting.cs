using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Two flat faces in the same place flicker as you move, because neither's in front. This says how far to bring each
    /// one out so that the smaller always shows.
    public static class Parting
    {
        /// Any less than this between two faces they overlap by is none.
        const float Touching = 0.3f;

        /// Something flat, in bulging pieces. `alike`: faces with the same number look the same, so it doesn't matter which shows.
        public struct Face
        {
            public Vector3[][] pieces;
            public Vector3 normal;
            public int alike;
        }

        /// `grain`: how many of the model's units go into one inch.
        public static float[] Lifts(IReadOnlyList<Face> faces, float gap, float grain = 1)
        {
            var lifts = new float[faces.Count];
            var areas = new float[faces.Count];
            var order = new int[faces.Count];
            for (var i = 0; i < order.Length; i++)
            {
                order[i] = i;
                foreach (var p in faces[i].pieces)
                    for (var k = 2; k < p.Length; k++) areas[i] += Vector3.Cross(p[k - 1] - p[0], p[k] - p[0]).magnitude;
            }
            System.Array.Sort(order, (a, b) => areas[a] != areas[b] ? areas[b].CompareTo(areas[a]) : a.CompareTo(b));
            var placed = new Dictionary<(int, int, int, int), List<(Vector2[] shape, Vector2 low, Vector2 high, float d, int alike)>>();
            var near = new List<float>();
            var touching = Touching * grain;
            foreach (var i in order)
            {
                var face = faces[i];
                var n = face.normal;
                var across = Vector3.Cross(n, Mathf.Abs(n.y) > 0.9f ? Vector3.forward : Vector3.up).normalized;
                var up = Vector3.Cross(across, n);
                var d = Vector3.Dot(face.pieces[0][0], n);
                var (x, y, z) = (Mathf.RoundToInt(n.x * 50), Mathf.RoundToInt(n.y * 50), Mathf.RoundToInt(n.z * 50));
                // Big enough that whatever could be in the way is in this one or the next.
                var step = gap * 8;
                var slot = Mathf.FloorToInt(d / step);
                near.Clear();
                var shapes = new List<(Vector2[] shape, Vector2 low, Vector2 high)>();
                foreach (var piece in face.pieces)
                {
                    var shape = System.Array.ConvertAll(piece, p => new Vector2(Vector3.Dot(p, across), Vector3.Dot(p, up)));
                    Vector2 low = shape[0], high = shape[0];
                    foreach (var p in shape) (low, high) = (Vector2.Min(low, p), Vector2.Max(high, p));
                    if (high.x - low.x < touching || high.y - low.y < touching) continue;
                    shapes.Add((shape, low, high));
                    for (var s = slot - 1; s <= slot + 1; s++)
                        if (placed.TryGetValue((x, y, z, s), out var there))
                            foreach (var o in there)
                                if (o.d > d - gap && o.alike != face.alike && o.low.x < high.x - touching && o.high.x > low.x + touching && o.low.y < high.y - touching && o.high.y > low.y + touching && !near.Contains(o.d) && Overlap(shape, o.shape, touching)) near.Add(o.d);
                }
                near.Sort();
                var to = d;
                foreach (var other in near)
                    if (Mathf.Abs(other - to) < gap * 0.99f) to = other + gap;
                lifts[i] = to - d;
                var key = (x, y, z, Mathf.FloorToInt(to / step));
                if (!placed.TryGetValue(key, out var mine)) placed[key] = mine = new();
                foreach (var (shape, low, high) in shapes) mine.Add((shape, low, high, to, face.alike));
            }
            return lifts;
        }

        /// Unless some edge of either has the whole of the other outside it.
        static bool Overlap(Vector2[] a, Vector2[] b, float touching)
        {
            static bool Apart(Vector2[] a, Vector2[] b, float touching)
            {
                for (var i = 0; i < a.Length; i++)
                {
                    var edge = a[(i + 1) % a.Length] - a[i];
                    if (edge.sqrMagnitude < 1e-12f) continue;
                    var out_ = new Vector2(edge.y, -edge.x).normalized;
                    float low = float.MaxValue, high = float.MinValue, near = float.MaxValue, far = float.MinValue;
                    foreach (var p in a) (low, high) = (Mathf.Min(low, Vector2.Dot(p, out_)), Mathf.Max(high, Vector2.Dot(p, out_)));
                    foreach (var p in b) (near, far) = (Mathf.Min(near, Vector2.Dot(p, out_)), Mathf.Max(far, Vector2.Dot(p, out_)));
                    if (near > high - touching || far < low + touching) return true;
                }
                return false;
            }
            return !Apart(a, b, touching) && !Apart(b, a, touching);
        }
    }
}
