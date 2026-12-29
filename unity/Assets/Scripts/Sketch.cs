using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace PumpDump
{
    /// A pen drawing you can walk about in: blank paper, and black lines that somebody's hand shook over. Everything's drawn
    /// three times, a little differently, and shown in turn, so it never quite holds still.
    public class Sketch : MonoBehaviour
    {
        const int Drawings = 3;
        const float Rate = 5, Dash = 16;

        class Lines
        {
            public readonly List<Vector3> at = new();
            public readonly List<int> corners = new();
        }

        readonly Lines paper = new();
        readonly Lines[] ink = { new(), new(), new() };
        readonly Renderer[] shown = new Renderer[Drawings];
        System.Random hand = new(5);
        /// How far a line strays.
        public float shake = 0.55f;
        /// Whether what's drawn can be bumped into.
        public bool solid = true;

        public static Sketch Begin(string name, Transform on)
        {
            var sketch = new GameObject(name).AddComponent<Sketch>();
            sketch.transform.SetParent(on, false);
            return sketch;
        }

        float Stray(float much) => much * ((float)hand.NextDouble() * 2 - 1);
        public Vector3 Astray(float much) => new(Stray(much), Stray(much), Stray(much));

        // ---- paper ----

        /// A blank block, with nothing to show where its edges are.
        public void Blank(Vector3 a, Vector3 b)
        {
            Vector3 low = Vector3.Min(a, b), high = Vector3.Max(a, b), middle = (a + b) / 2, half = (high - low) / 2;
            foreach (var n in new[] { Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back })
            {
                var up = n.y != 0 ? Vector3.forward : Vector3.up;
                var right = Vector3.Cross(n, up);
                Vector3 face = middle + Vector3.Scale(n, half), u = Vector3.Scale(up, half), r = Vector3.Scale(right, half);
                Sheet(face - r - u, face - r + u, face + r + u, face + r - u);
            }
            if (!solid) return;
            var go = new GameObject("Paper") { layer = World.Layer };
            go.transform.SetParent(transform, false);
            go.transform.localPosition = middle;
            go.AddComponent<BoxCollider>().size = high - low;
        }

        /// A flat piece, any shape, by its corners.
        public void Sheet(params Vector3[] corners)
        {
            var i = paper.at.Count;
            paper.at.AddRange(corners);
            for (var k = 2; k < corners.Length; k++) paper.corners.AddRange(new[] { i, i + k - 1, i + k });
        }

        // ---- ink ----

        /// A line through some points, `thick` across.
        public void Line(float thick, params Vector3[] points)
        {
            foreach (var drawing in ink)
            {
                var last = points[0] + Astray(shake);
                for (var k = 1; k < points.Length; k++)
                {
                    var steps = Mathf.Max(1, Mathf.CeilToInt(Vector3.Distance(points[k - 1], points[k]) / Dash));
                    for (var s = 1; s <= steps; s++)
                    {
                        var next = Vector3.Lerp(points[k - 1], points[k], s / (float)steps) + Astray(shake);
                        Stroke(drawing, last, next, thick / 2 * (1 + Stray(0.25f)));
                        last = next;
                    }
                }
            }
        }

        /// Three-sided, so it's a line from wherever you look.
        static void Stroke(Lines to, Vector3 a, Vector3 b, float r)
        {
            var way = (b - a).normalized;
            if (way == Vector3.zero) return;
            var side = Vector3.Cross(way, Mathf.Abs(way.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
            var up = Vector3.Cross(side, way);
            (a, b) = (a - way * r, b + way * r);
            var i = to.at.Count;
            for (var k = 0; k < 3; k++)
            {
                var off = (side * Mathf.Cos(k * 2.0944f) + up * Mathf.Sin(k * 2.0944f)) * r * 1.2f;
                to.at.Add(a + off);
                to.at.Add(b + off);
            }
            for (var k = 0; k < 3; k++)
            {
                int p = i + 2 * k, q = i + 2 * ((k + 1) % 3);
                to.corners.AddRange(new[] { p, p + 1, q, q, p + 1, q + 1 });
            }
        }

        /// The twelve edges of a block.
        public void Edges(Vector3 a, Vector3 b, float thick = 1.3f)
        {
            Vector3 low = Vector3.Min(a, b), high = Vector3.Max(a, b);
            foreach (var y in new[] { low.y, high.y })
                Line(thick, new(low.x, y, low.z), new(high.x, y, low.z), new(high.x, y, high.z), new(low.x, y, high.z), new(low.x, y, low.z));
            foreach (var x in new[] { low.x, high.x }) foreach (var z in new[] { low.z, high.z }) Line(thick, new(x, low.y, z), new(x, high.y, z));
        }

        /// A drawn block: paper, and its edges.
        public void Block(Vector3 a, Vector3 b, float thick = 1.1f)
        {
            Blank(a, b);
            Edges(a, b, thick);
        }

        public void Ring(Vector3 middle, Vector3 right, Vector3 up, float r, float thick = 1)
        {
            var points = new Vector3[13];
            for (var k = 0; k < 13; k++) points[k] = middle + (right * Mathf.Cos(k * Mathf.PI / 6) + up * Mathf.Sin(k * Mathf.PI / 6)) * r;
            Line(thick, points);
        }

        /// Gone over and over along a path, wandering up to `wide` off it, until it's black.
        public void Scribble(int times, float thick, Vector3 wide, params Vector3[] path)
        {
            for (var t = 0; t < times; t++)
            {
                var points = new Vector3[path.Length];
                for (var k = 0; k < path.Length; k++) points[k] = path[k] + Vector3.Scale(Astray(1), wide);
                Line(thick, points);
            }
        }

        // ---- writing ----

        /// Each letter's strokes on a grid four across and six up: two digits to a point.
        static readonly Dictionary<char, string> Letters = new()
        {
            ['A'] = "002640 1232", ['B'] = "000636454333 03334341300", ['C'] = "4536160501103041", ['D'] = "00062644422000", ['E'] = "46060040 0333", ['F'] = "460600 0333", ['G'] = "45361605011030414323",
            ['H'] = "0600 4640 0343", ['I'] = "2620", ['J'] = "4641301001", ['K'] = "0600 460340", ['L'] = "060040", ['M'] = "0006234640", ['N'] = "00064046", ['O'] = "160501103041453616", ['P'] = "00063645443303",
            ['Q'] = "160501103041453616 2240", ['R'] = "00063645443303 2340", ['S'] = "453616050413334241301001", ['T'] = "0646 2620", ['U'] = "060110304146", ['V'] = "062046", ['W'] = "0610233046", ['X'] = "0640 4600",
            ['Y'] = "062346 2320", ['Z'] = "06460040", ['.'] = "2021", ['?'] = "051636454423 2021", ['\''] = "2625", ['1'] = "152620", ['2'] = "05163645440040", ['3'] = "05163645332342413010",
        };

        /// Written on something: the middle of the words, which way they run and which way's up, and how tall. `|` starts a new line.
        public void Write(string words, Vector3 middle, Vector3 right, Vector3 up, float tall, float thick = 1.5f)
        {
            var lines = words.Split('|');
            for (var n = 0; n < lines.Length; n++)
            {
                float unit = tall / 6, step = unit * 5.4f;
                var start = middle - right * ((lines[n].Length * step - unit * 1.4f) / 2) + up * (((lines.Length - 1) / 2f - n) * tall * 1.7f - tall / 2);
                for (var i = 0; i < lines[n].Length; i++)
                {
                    if (!Letters.TryGetValue(lines[n][i], out var strokes)) continue;
                    var foot = start + right * (i * step) + up * Stray(unit * 0.5f);
                    foreach (var stroke in strokes.Split(' '))
                    {
                        var points = new Vector3[stroke.Length / 2];
                        for (var k = 0; k < points.Length; k++) points[k] = foot + right * ((stroke[2 * k] - '0') * unit) + up * ((stroke[2 * k + 1] - '0') * unit);
                        Line(thick, points);
                    }
                }
            }
        }

        public static bool Knows(string words)
        {
            foreach (var c in words) if (c is not (' ' or '|') && !Letters.ContainsKey(c)) return false;
            return true;
        }

        // ---- finishing ----

        public void Finish()
        {
            Show(paper, Kit.I.paper);
            for (var i = 0; i < Drawings; i++) shown[i] = Show(ink[i], Kit.I.ink);
            Turn();
        }

        Renderer Show(Lines lines, Material look)
        {
            var mesh = new Mesh { name = "Sketch", indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(lines.at);
            // The shader tints by them.
            var white = new Color[lines.at.Count];
            System.Array.Fill(white, Color.white);
            mesh.SetColors(white);
            mesh.SetTriangles(lines.corners, 0);
            var go = new GameObject("Lines");
            go.transform.SetParent(transform, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = look;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            return r;
        }

        void Turn()
        {
            for (var i = 0; i < Drawings; i++) shown[i].enabled = i == Mathf.FloorToInt(Time.time * Rate) % Drawings;
        }

        void Update()
        {
            if (shown[0]) Turn();
        }
    }
}
