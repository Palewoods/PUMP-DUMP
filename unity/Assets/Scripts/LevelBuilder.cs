using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace PumpDump
{
    /// What a plain surface is made of. Each has a texture of the same name.
    public enum Surface { Asphalt, Ballast, Brick, Cabin, Carpet, Ceiling, Concrete, Corrugated, Deck, Dirt, Grass, Grating, Hazard, Hull, Marble, Paving, Planks, Plates, Roof, Slabs, Tiles, Veneer, Wall, Weave, White, Count }

    /// Puts a level together: boxes to collide with, and either painted sides for them or a model in
    /// their place. All the plain surfaces of a kind end up in one mesh.
    ///
    /// Positions are given as the levels were first drawn, with -Z ahead; `V` turns them round.
    public class LevelBuilder
    {
        const float Tile = 128;
        /// How high the grime at the foot of a wall reaches, and how far shade spreads over the ground.
        const float Grime = 80, Shade = 46;

        class Patch
        {
            public readonly List<Vector3> at = new(), normals = new();
            public readonly List<Vector2> uvs = new();
            public readonly List<Color> colours = new();
            public readonly List<int> corners = new();
        }

        public readonly Transform root;
        public readonly List<(Vector3 at, float times)> lamps = new();
        /// The light here, if it isn't the level's.
        public Mood mood;
        readonly Patch[] patches = new Patch[(int)Surface.Count];
        readonly Patch shade = new(), tufts = new();
        /// Every flat face so far, and where in its patch its corners start.
        readonly List<(Patch patch, int from, int count, Vector3 normal, bool level)> flats = new();
        readonly Transform solid;

        public LevelBuilder(Transform root)
        {
            this.root = root;
            solid = new GameObject("Solid").transform;
            solid.SetParent(root, false);
            for (var i = 0; i < patches.Length; i++) patches[i] = new Patch();
        }

        /// Pieces of the level that come and go by themselves, each under an object of its own.
        public readonly List<LevelBuilder> parts = new();

        /// The start of one, to be built like the rest and found by its name later.
        public LevelBuilder Part(string name)
        {
            var go = new GameObject(name).transform;
            go.SetParent(root, false);
            var part = new LevelBuilder(go) { along = along, turned = turned, about = about, times = times, shift = shift };
            parts.Add(part);
            return part;
        }

        public static Vector3 V(float x, float y, float z) => new(x, y, -z);

        /// How much further ahead everything is put than it says: a stretch of a level drawn in one place can stand in another.
        public float along;
        /// And what of it is turned, about where, and made so many times bigger: for rooms that aren't the right way up.
        public Quaternion turned = Quaternion.identity;
        public Vector3 about;
        public float times = 1;
        /// And moved over, last of all.
        public Vector3 shift;
        public Vector3 Moved(Vector3 at) => about + turned * ((at - about) * times) + Vector3.forward * along + shift;
        public Portal Doorway(Vector3 middle, Vector3 out_, float wide, float high) =>
            PumpDump.Portal.Put(root, Moved(middle), turned * Quaternion.LookRotation(out_, Mathf.Abs(out_.y) > 0.5f ? Vector3.forward : Vector3.up), new Vector2(wide, high) * times);

        /// `size`: candles light less than a lamp does.
        public void Light(Vector3 at, float size = 1) => lamps.Add((Moved(at), times * size));

        // ---- boxes ----

        /// Something to bump into, between two opposite corners.
        public void Solid(Vector3 a, Vector3 b, bool metal = false) => Collide((a + b) / 2, Abs(b - a), Quaternion.identity, metal);

        /// Bullets ring on metal and chip the rest: they go by the name.
        public void Collide(Vector3 middle, Vector3 size, Quaternion turn, bool metal = false)
        {
            var go = new GameObject(metal ? "Metal" : "Box") { layer = World.Layer };
            go.transform.SetParent(solid, false);
            go.transform.SetPositionAndRotation(Moved(middle), turned * turn);
            go.AddComponent<BoxCollider>().size = size * times;
        }

        static Vector3 Abs(Vector3 v) => new(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));

        /// A painted box you can stand on and run along.
        public void Box(Vector3 a, Vector3 b, Surface side, Surface top, bool grounded = true)
        {
            Solid(a, b, side is Surface.Plates or Surface.Hazard or Surface.Corrugated or Surface.Grating or Surface.Hull or Surface.Cabin);
            Trim(a, b, side, top, grounded);
        }

        public void Box(Vector3 a, Vector3 b, Surface all) => Box(a, b, all, all);

        /// A slab of ground with pieces taken out of it, each between two corners: a pit if it reaches the top, a cave if
        /// it doesn't.
        public void Ground(Vector3 a, Vector3 b, Surface side, Surface top, params (Vector3 a, Vector3 b)[] holes)
        {
            Vector3 low = Vector3.Min(a, b), high = Vector3.Max(a, b);
            foreach (var (z0, z1) in Bands(low.z, high.z, holes, 2))
            {
                var here = System.Array.FindAll(holes, h => Mathf.Min(h.a.z, h.b.z) < z1 && Mathf.Max(h.a.z, h.b.z) > z0);
                foreach (var (x0, x1) in Bands(low.x, high.x, here, 0))
                {
                    // From the bottom up, whatever's left between the holes.
                    var under = System.Array.FindAll(here, h => Mathf.Min(h.a.x, h.b.x) < x1 && Mathf.Max(h.a.x, h.b.x) > x0);
                    System.Array.Sort(under, (h, k) => Mathf.Min(h.a.y, h.b.y).CompareTo(Mathf.Min(k.a.y, k.b.y)));
                    var y = low.y;
                    foreach (var hole in under)
                    {
                        var floor = Mathf.Min(hole.a.y, hole.b.y);
                        if (floor > y) Box(new(x0, y, z0), new(x1, floor, z1), side, side, false);
                        y = Mathf.Max(y, Mathf.Max(hole.a.y, hole.b.y));
                    }
                    if (y < high.y) Box(new(x0, y, z0), new(x1, high.y, z1), side, top, false);
                }
            }
        }

        /// From `low` to `high`, cut wherever a hole begins or ends.
        static List<(float, float)> Bands(float low, float high, (Vector3 a, Vector3 b)[] holes, int axis)
        {
            var cuts = new SortedSet<float> { low, high };
            foreach (var (a, b) in holes)
                foreach (var at in new[] { a[axis], b[axis] })
                    if (at > low && at < high) cuts.Add(at);
            var bands = new List<(float, float)>();
            var from = low;
            foreach (var to in cuts)
            {
                if (to > from) bands.Add((from, to));
                from = to;
            }
            return bands;
        }

        /// Only the look of a box: ledges, skirtings, piers. `grounded`: dirty at the foot, and shades the ground.
        public void Trim(Vector3 a, Vector3 b, Surface side, Surface top, bool grounded = false)
        {
            var middle = (a + b) / 2;
            var half = Abs(b - a) / 2;
            Faces(middle, half, Quaternion.identity, side, top, grounded);
            if (grounded) Under(middle, half);
        }

        /// Shade on the ground round something: a strip along each side and a corner between.
        void Under(Vector3 middle, Vector3 half)
        {
            var y = middle.y - half.y + 0.6f;
            float x0 = middle.x - half.x, x1 = middle.x + half.x, z0 = middle.z - half.z, z1 = middle.z + half.z;
            var reach = Mathf.Min(Shade, half.y * 2);
            var dark = new Color(0, 0, 0, 0.55f);
            var clear = new Color(0, 0, 0, 0);
            void Strip(Vector2 p, Vector2 q, Vector2 outP, Vector2 outQ) => Quad(shade, Moved(new(p.x, y, p.y)), Moved(new(outP.x, y, outP.y)), Moved(new(outQ.x, y, outQ.y)), Moved(new(q.x, y, q.y)), turned * Vector3.up, Vector2.zero, Vector2.zero, dark, clear);
            Strip(new(x0, z1), new(x1, z1), new(x0, z1 + reach), new(x1, z1 + reach));
            Strip(new(x1, z0), new(x0, z0), new(x1, z0 - reach), new(x0, z0 - reach));
            Strip(new(x1, z1), new(x1, z0), new(x1 + reach, z1), new(x1 + reach, z0));
            Strip(new(x0, z0), new(x0, z1), new(x0 - reach, z0), new(x0 - reach, z1));
            foreach (var (x, z, sx, sz) in new[] { (x1, z1, 1, 1), (x1, z0, 1, -1), (x0, z0, -1, -1), (x0, z1, -1, 1) })
            {
                var i = shade.at.Count;
                shade.at.AddRange(new[] { Moved(new(x, y, z)), Moved(new(x + sx * reach, y, z)), Moved(new(x + sx * reach * 0.7f, y, z + sz * reach * 0.7f)), Moved(new(x, y, z + sz * reach)) });
                for (var k = 0; k < 4; k++)
                {
                    shade.normals.Add(turned * Vector3.up);
                    shade.uvs.Add(Vector2.zero);
                    shade.colours.Add(k == 0 ? dark : clear);
                }
                shade.corners.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
            }
        }

        void Faces(Vector3 middle, Vector3 half, Quaternion turn, Surface side, Surface top, bool grounded)
        {
            middle = Moved(middle);
            half *= times;
            turn = turned * turn;
            float tile = Tile * times, grime = Grime * times;
            foreach (var n in new[] { Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back })
            {
                var flat = n.y != 0;
                var up = flat ? Vector3.forward * n.y : Vector3.up;
                var right = Vector3.Cross(n, up);
                var patch = patches[(int)(n.y > 0 ? top : side)];
                float w = Mathf.Abs(Vector3.Dot(right, half)), h = Mathf.Abs(Vector3.Dot(up, half)), d = Mathf.Abs(Vector3.Dot(n, half));
                var face = middle + turn * (n * d);
                Vector3 r = turn * right, u = turn * up;
                Vector2 At(float x, float y) => new((Vector3.Dot(middle, r) + x) / tile, (Vector3.Dot(middle, u) + y) / tile);
                void Part(float low, float high, Color foot, Color head)
                {
                    flats.Add((patch, patch.at.Count, 4, turn * n, turn == turned));
                    Quad(patch, face - r * w + u * low, face - r * w + u * high, face + r * w + u * high, face + r * w + u * low, turn * n, At(-w, low), At(w, high), foot, head);
                }
                var under = n.y < 0 ? Color.white * 0.55f : Color.white;
                if (flat || !grounded) Part(-h, h, under, under);
                else
                {
                    var split = Mathf.Min(-h + grime, h);
                    Part(-h, split, new Color(0.36f, 0.34f, 0.36f), Color.white);
                    if (split < h) Part(split, h, Color.white, Color.white);
                }
            }
        }

        /// Corners clockwise from the bottom left, as seen from the front.
        static void Quad(Patch p, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 normal, Vector2 uvLow, Vector2 uvHigh, Color foot, Color head)
        {
            var i = p.at.Count;
            p.at.AddRange(new[] { a, b, c, d });
            for (var k = 0; k < 4; k++) p.normals.Add(normal);
            p.uvs.AddRange(new[] { uvLow, new Vector2(uvLow.x, uvHigh.y), uvHigh, new Vector2(uvHigh.x, uvLow.y) });
            p.colours.AddRange(new[] { foot, head, head, foot });
            p.corners.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
        }

        /// A flat piece of any shape, its corners clockwise as seen from the front, with no thickness and nothing to bump into.
        void Piece(Surface surface, Vector3 normal, params Vector3[] corners)
        {
            var p = patches[(int)surface];
            var i = p.at.Count;
            flats.Add((p, i, corners.Length, normal, true));
            var up = normal.y > 0.5f ? Vector3.forward : Vector3.up;
            var right = Vector3.Cross(normal, up).normalized;
            foreach (var corner in corners)
            {
                var c = Moved(corner);
                p.at.Add(c);
                p.normals.Add(normal);
                p.uvs.Add(new Vector2(Vector3.Dot(c, right), Vector3.Dot(c, up)) / Tile);
                p.colours.Add(Color.white);
            }
            for (var k = 2; k < corners.Length; k++) p.corners.AddRange(new[] { i, i + k - 1, i + k });
        }

        /// The front of a ship: a deck `half` wide at `z` that comes to a point `reach` further back, with a rail round it.
        public void Bow(float half, float z, float reach, float low, float rail)
        {
            const int Bends = 14;
            const float Thick = 14;
            Vector3 At(int k, int s, float y, float inside = 0)
            {
                var a = Mathf.PI / 2 * k / Bends;
                return V(s * Mathf.Max(0, half - inside) * Mathf.Cos(a), y, z + (reach - inside) * Mathf.Sin(a));
            }
            Solid(V(-half, low, z), V(half, 0, z + reach + 100), true);
            for (var k = 0; k < Bends; k++)
            {
                Piece(Surface.Deck, Vector3.up, At(k + 1, -1, 0), At(k, -1, 0), At(k, 1, 0), At(k + 1, 1, 0));
                foreach (var s in new[] { -1, 1 })
                {
                    Vector3 a = At(k, s, 0), b = At(k + 1, s, 0), c = At(k, s, 0, Thick), d = At(k + 1, s, 0, Thick);
                    var out_ = Vector3.Cross(Vector3.up, b - a).normalized * s;
                    if (Vector3.Dot(out_, a + b - 2 * V(0, 0, z)) < 0) out_ = -out_;
                    void Wall(Surface surface, Vector3 n, Vector3 from, Vector3 to, float y0, float y1)
                    {
                        if (Vector3.Dot(Vector3.Cross(n, Vector3.up), to - from) < 0) (from, to) = (to, from);
                        Piece(surface, n, from + Vector3.up * y0, from + Vector3.up * y1, to + Vector3.up * y1, to + Vector3.up * y0);
                    }
                    Wall(Surface.Hull, out_, a, b, low, rail);
                    Wall(Surface.Hull, -out_, c, d, 0, rail);
                    var top = new[] { a, b, d, c };
                    if (Vector3.Cross(b - a, d - a).y < 0) System.Array.Reverse(top);
                    Piece(Surface.Planks, Vector3.up, System.Array.ConvertAll(top, q => q + Vector3.up * rail));
                    var middle = (a + b) / 2 + out_ * (30 - Thick);
                    Collide(middle + Vector3.up * 1100, new Vector3(60, 2200, Vector3.Distance(a, b) + 30), Quaternion.LookRotation(b - a), true);
                }
            }
        }

        /// Water between two corners: see Sea.
        public void Sea(Vector3 a, Vector3 b, float swell, float way, Vector4 ship) => PumpDump.Sea.Put(root, Moved(a), Moved(b), swell, way, ship);

        /// A sloping slab whose top runs straight from `low` to `high`. The low end carries on a little way
        /// down, so there's no lip where it meets the ground.
        public void Slope(Vector3 low, Vector3 high, float width, Surface surface) => Slope(low, high, width, surface, 16, true);

        /// The same, `thick`; or only something to bump into, if a model shows it.
        public void Slope(Vector3 low, Vector3 high, float width, Surface surface, float thick, bool seen)
        {
            const float Sunk = 32;
            var along = (high - low).normalized;
            low -= along * Sunk;
            var turn = Quaternion.LookRotation(along, Vector3.up);
            var middle = (low + high) / 2 - turn * Vector3.up * (thick / 2);
            var size = new Vector3(width, thick, Vector3.Distance(low, high));
            Collide(middle, size, turn);
            if (seen) Faces(middle, size / 2, turn, surface, surface, false);
        }

        /// A ramp rising ahead from the floor at `z`, with a platform at the top.
        public void Ramp(float x, float z, float run, float degrees, float width)
        {
            var rise = run * Mathf.Tan(degrees * Mathf.Deg2Rad);
            Slope(V(x, 0, z), V(x, rise, z - run), width, Surface.Planks);
            Box(V(x - width / 2, 0, z - run - 240), V(x + width / 2, rise, z - run), Surface.Concrete, Surface.Planks);
        }

        /// `count` steps climbing ahead from `z`, 32 deep, with a landing at the top.
        public void Stairs(float x, float z, float rise, int count, float width, float y = 0)
        {
            var back = z - 32 * count - 160;
            for (var k = 0; k < count; k++)
                Box(V(x - width / 2, y, back), V(x + width / 2, y + rise * (k + 1), z - 32 * k), Surface.Concrete, Surface.Concrete, k == count - 1);
        }

        /// Steps up to a ledge whose edge is at `z`; `side` is +1 for steps on the near side of it.
        public void StepsUp(float x0, float x1, float z, float height, float side)
        {
            for (var k = 1; height - 16 * k > 0; k++)
                Box(V(x0, 0, z + side * 32 * (k - 1)), V(x1, height - 16 * k, z + side * 32 * k), Surface.Concrete);
        }

        /// Walls all the way round, 32 thick, just outside the area, with a coping, a skirting and piers.
        public void Perimeter(float x0, float z0, float x1, float z1, float height)
        {
            const float T = 32;
            Box(V(x0 - T, 0, z0 + T), V(x0, height, z1 - T), Surface.Brick, Surface.Concrete);
            Box(V(x1, 0, z0 + T), V(x1 + T, height, z1 - T), Surface.Brick, Surface.Concrete);
            Box(V(x0, 0, z0 + T), V(x1, height, z0), Surface.Brick, Surface.Concrete);
            Box(V(x0, 0, z1), V(x1, height, z1 - T), Surface.Brick, Surface.Concrete);
            void Band(float y, float h, float out_, Surface s)
            {
                Trim(V(x0, y, z0), V(x0 + out_, y + h, z1), s, s);
                Trim(V(x1 - out_, y, z0), V(x1, y + h, z1), s, s);
                Trim(V(x0, y, z0 - out_), V(x1, y + h, z0), s, s);
                Trim(V(x0, y, z1), V(x1, y + h, z1 + out_), s, s);
            }
            Band(0, 30, 5, Surface.Concrete);
            Band(height - 18, 22, 10, Surface.Concrete);
            for (var y = 380f; y < height - 100; y += 380) Band(y, 14, 5, Surface.Concrete);
            for (var z = z0 - 300; z > z1 + 100; z -= 600)
            {
                Trim(V(x0, 0, z + 22), V(x0 + 9, height, z - 22), Surface.Brick, Surface.Concrete);
                Trim(V(x1 - 9, 0, z + 22), V(x1, height, z - 22), Surface.Brick, Surface.Concrete);
            }
        }

        // ---- indoors ----

        /// How thick a room's walls are.
        public const float Thick = 16;

        /// A way through a wall: on the 'n'ear side, the 'f'ar one, or the one at the low or high x ('w' and 'e'); how far along
        /// it (x, or z as drawn), and how big.
        public struct Way
        {
            public char side;
            public float at, wide, high;
            public Way(char side, float at, float wide = 96, float high = 114) => (this.side, this.at, this.wide, this.high) = (side, at, wide, high);
        }

        /// Four walls, a floor at `y` and a ceiling `high` over it, all as measured inside. `ceiling` null leaves it open.
        public void Room(float x0, float x1, float y, float high, float z0, float z1, Surface floor, Surface wall, Surface? ceiling, params Way[] ways)
        {
            const float T = Thick;
            Box(V(x0 - T, y - T, z0 + T), V(x1 + T, y, z1 - T), floor, floor, false);
            if (ceiling is { } over) Box(V(x0 - T, y + high, z0 + T), V(x1 + T, y + high + T, z1 - T), over, over, false);
            Wall('n', x0 - T, x1 + T, z0, y, high, wall, ways);
            Wall('f', x0 - T, x1 + T, z1, y, high, wall, ways);
            Wall('w', z1, z0, x0, y, high, wall, ways);
            Wall('e', z1, z0, x1, y, high, wall, ways);
        }

        /// One wall of a room, its face at `face`, with the ways through it left out.
        public void Wall(char side, float from, float to, float face, float y, float high, Surface surface, params Way[] ways)
        {
            const float T = Thick;
            void Piece(float a, float b, float low, float top)
            {
                if (b - a < 0.1f || top - low < 0.1f) return;
                var out_ = side is 'n' or 'e' ? face + T : face - T;
                if (side is 'n' or 'f') Box(V(a, low, face), V(b, top, out_), surface, surface, low <= y + 0.1f);
                else Box(V(face, low, a), V(out_, top, b), surface, surface, low <= y + 0.1f);
            }
            var at = from;
            var mine = System.Array.FindAll(ways, w => w.side == side);
            System.Array.Sort(mine, (a, b) => a.at.CompareTo(b.at));
            foreach (var way in mine)
            {
                Piece(at, way.at - way.wide / 2, y, y + high);
                Piece(way.at - way.wide / 2, way.at + way.wide / 2, y + way.high, y + high);
                at = way.at + way.wide / 2;
            }
            Piece(at, to, y, y + high);
        }

        /// A painted slab turned any way at all, with nothing to bump into.
        public void Slab(Vector3 middle, Vector3 size, Quaternion turn, Surface side, Surface top) => Faces(middle, size / 2, turn, side, top, false);

        /// A lamp in the ceiling at `at`: a tray of light, and what it throws.
        public void Strip(Vector3 at, float yaw = 0)
        {
            Model("CeilingLamp", at, yaw);
            Light(at - Vector3.up * 14);
        }

        // ---- models ----

        public GameObject Model(string name, Vector3 at, float yaw = 0, float scale = 1) => Model(name, at, yaw, Vector3.one * scale);

        public GameObject Model(string name, Vector3 at, float yaw, Vector3 scale)
        {
            var go = Object.Instantiate(Kit.I.Prop(name), root);
            go.name = name;
            go.transform.SetPositionAndRotation(Moved(at), turned * Quaternion.Euler(0, yaw, 0) * go.transform.rotation);
            go.transform.localScale = Vector3.Scale(go.transform.localScale, scale) * times;
            return go;
        }

        /// Somebody made of straw and sacking, for want of a real one.
        public void Family(Vector3 at, float yaw, float scale)
        {
            var go = Object.Instantiate(Kit.I.dummy, root);
            go.name = "Family";
            go.transform.SetPositionAndRotation(Moved(at), Quaternion.Euler(0, yaw, 0) * go.transform.rotation);
            go.transform.localScale *= scale;
        }

        /// A model with a box to bump into, `size` across and high.
        public void Thing(string name, Vector3 at, Vector3 size, float yaw = 0, float scale = 1)
        {
            Model(name, at, yaw, scale);
            Collide(at + Vector3.up * (size.y / 2), size, Quaternion.Euler(0, yaw, 0), name is not ("Pallet" or "Tyres" or "WaterTower" or "Cargo" or "Hut" or "Board"));
            Under(at + Vector3.up * (size.y / 2), size * 0.42f);
        }

        /// Right across from `x0` to `x1`, with a way through for a gate, and nothing to be done about getting over it.
        public void Barrier(float z, float x0, float x1, Lock way, float top, Surface side, Surface cap, float thick = 14)
        {
            float a = way.gate.x - way.wide / 2, c = way.gate.x + way.wide / 2;
            foreach (var (from, to, post) in new[] { (x0, a, a - 9), (c, x1, c + 9) })
            {
                Box(V(from, 0, z), V(to, top, z - thick), side, cap);
                Trim(V(post - 11, 0, z + 7), V(post + 11, Mathf.Max(top, way.high) + 12, z - thick - 7), Surface.Plates, Surface.Plates);
            }
            if (top > way.high) Box(V(a, way.high, z), V(c, top, z - thick), side, cap, false);
            Trim(V(a - 20, Mathf.Max(top, way.high) - 2, z + 5), V(c + 20, Mathf.Max(top, way.high) + 9, z - thick - 5), Surface.Hazard, Surface.Hazard);
            Solid(V(x0, top, z), V(x1, 2400, z - thick));
        }

        /// A house facing the road down the middle: a long low one, or a tall one with a porch. Its front door
        /// stands open on a hall deep enough to stand in. The numbers match blender/suburb.py.
        public void House(string name, float x, float z, bool tall)
        {
            var turn = Quaternion.Euler(0, x < 0 ? 90 : -90, 0);
            var at = V(x, 0, z);
            Model(name, at, turn.eulerAngles.y);
            void Block(float x0, float x1, float y0, float y1, float z0, float z1)
            {
                var a = new Vector3(x0, y0, z0);
                var b = new Vector3(x1, y1, z1);
                Collide(at + turn * ((a + b) / 2), b - a, turn);
            }
            void Tiles(float x0, float x1, float low, float high, float eave, float ridge)
            {
                var up = new Vector3(0, high - low, ridge - eave);
                var lie = Quaternion.LookRotation(up, Vector3.up);
                Collide(at + turn * (new Vector3((x0 + x1) / 2, (low + high) / 2, (eave + ridge) / 2) - lie * Vector3.up * 4), new Vector3(x1 - x0, 8, up.magnitude), turn * lie);
            }
            float wide = tall ? 202 : 242, front = tall ? 112 : 132, height = tall ? 236 : 126;
            foreach (var s in new[] { -1, 1 }) Block(Mathf.Min(s * 32, s * wide), Mathf.Max(s * 32, s * wide), 0, height, -172, front);
            Block(-32, 32, 0, height, -172, front - 78);
            Block(-32, 32, 104, height, front - 78, front);
            Block(-32, 32, 0, 12, front - 78, front);
            if (tall)
            {
                Tiles(-222, 222, 226, 342, 140, -30);
                Tiles(-222, 222, 226, 342, -200, -30);
                Block(195, 229, 0, 380, -53, -27);
                Block(-202, 202, 0, 12, front, 199);
                Block(-45, 45, 0, 6, 199, 216);
                Tiles(-208, 208, 115, 138, 206, 108);
                foreach (var post in new[] { -194, -60, 60, 194 }) Block(post - 4, post + 4, 12, 110, 188, 196);
            }
            else
            {
                Tiles(-262, 262, 116, 220, 160, -20);
                Tiles(-262, 262, 116, 220, -200, -20);
                Block(-167, -133, 150, 262, -93, -67);
                Block(-55, 55, 0, 11, front, 187);
                Block(-42, 42, 0, 5, 187, 203);
                Block(-62, 62, 105, 112, front, 192);
                Block(wide, 420, 0, 104, -166, 88);
                Tiles(238, 434, 98, 172, 110, -39);
                Tiles(238, 434, 98, 172, -188, -39);
            }
            Under(at + Vector3.up * 50 + turn * new Vector3(0, 0, -20), new Vector3(150, 50, wide));
        }

        /// A log cabin 340 deep and 400 along, its door towards the path (`face` 1 for +x), with room to fight in.
        public void Cabin(float x, float z, int face)
        {
            const float deep = 170, half = 200, high = 134;
            void Wall(float x0, float x1, float z0, float z1, float low, float top)
            {
                Box(V(x + face * x0, low, z + z0), V(x + face * x1, top, z + z1), Surface.Planks, Surface.Planks, low == 0);
                // The logs' ends, crossing at the corners.
                if (low == 0) foreach (var end in new[] { z0, z1 }) Trim(V(x + face * x0 - 3, 0, z + end + 5), V(x + face * x1 + 3, top, z + end - 5), Surface.Planks, Surface.Planks);
            }
            foreach (var s in new[] { -1, 1 })
            {
                Wall(-deep, deep, s * half, s * (half - 16), 0, high);
                Wall(deep, deep - 16, s * half, s * 55, 0, high);
                Slope(V(x + s * (deep + 40), high - 14, z), V(x, high + 96, z), 2 * half + 60, Surface.Roof);
                Picture(face * s > 0 ? "WindowLit" : "WindowDark", V(x, 78, z + s * half), s < 0 ? Vector3.forward : Vector3.back, 44);
                // Bunks.
                Box(V(x - face * (deep - 18), 24, z + s * 178), V(x - face * 20, 32, z + s * 134), Surface.Planks, Surface.Concrete, false);
                Trim(V(x - face * (deep - 22), 0, z + s * 176), V(x - face * (deep - 28), 24, z + s * 136), Surface.Planks, Surface.Planks);
                Trim(V(x - face * 26, 0, z + s * 176), V(x - face * 32, 24, z + s * 136), Surface.Planks, Surface.Planks);
                for (var k = 0; k < 6; k++) // the gable, a log at a time
                    Trim(V(x - 205 * (1 - (14 * k + 32) / 110f), high + 14 * k, z + s * half), V(x + 205 * (1 - (14 * k + 32) / 110f), high + 14 * (k + 1), z + s * (half - 14)), Surface.Planks, Surface.Planks);
            }
            Wall(-deep, -deep + 16, half, -half, 0, high);
            Wall(deep, deep - 16, 55, -55, 110, high);
            Trim(V(x - deep, 0, z + half), V(x + deep, 1, z - half), Surface.Planks, Surface.Planks);
            Hang(V(x, high - 8, z));
        }

        public void Pine(float x, float z, float size, float yaw)
        {
            Model("Pine", V(x, 0, z), yaw, size);
            Solid(V(x - 11, 0, z + 11), V(x + 11, 300 * size, z - 11));
        }

        public void Crate(float x, float y, float z, float size)
        {
            // The same crate at quarter turns, so they don't all show the same side.
            var turn = Mathf.Abs(Mathf.RoundToInt(x + z)) / 10 % 4 * 90;
            Model("Crate", V(x, y, z), turn, size / 64);
            Solid(V(x - size / 2, y, z + size / 2), V(x + size / 2, y + size, z - size / 2));
            Under(V(x, y + size / 2, z), Vector3.one * (size / 2));
        }

        static readonly string[] Paints = { "Red", "Blue", "Green", "Ochre" };

        /// Shipping containers, 96 x 102 x 480, stacked: along the way you go, or `across` it.
        public void Containers(float x, float z, int count, int paint, bool across = false, float y = 0)
        {
            var half = across ? new Vector3(240, 51, 48) : new Vector3(48, 51, 240);
            for (var k = 0; k < count; k++)
            {
                var at = V(x, y + 102 * k, z);
                Model("Container" + Paints[(paint + k) % 4], at, k % 2 * 180 + (across ? 90 : 0));
                Collide(at + Vector3.up * 51, half * 2, Quaternion.identity, true);
            }
            Under(V(x, y + 51, z), half);
        }

        /// A container open at both ends, to walk through the way you go.
        public void Carriage(float x, float z)
        {
            Model("Carriage", V(x, 0, z));
            foreach (var s in new[] { -1, 1 }) Solid(V(x + s * 40, 0, z + 240), V(x + s * 48, 102, z - 240), true);
            Solid(V(x - 41, 0, z + 237), V(x + 41, 8, z - 237));
            Solid(V(x - 41, 95, z + 240), V(x + 41, 102, z - 240), true);
            Under(V(x, 51, z), new Vector3(48, 51, 240));
        }

        /// Something 1000 long on the rails, standing along the way you go; `deck` is how high it's solid.
        public void Wagon(string name, float x, float z, float deck, float half = 80, bool about = false)
        {
            Model(name, V(x, 8, z), about ? -90 : 90);
            Solid(V(x - half, 0, z + 500), V(x + half, deck, z - 500), true);
            Under(V(x, deck / 2, z), new Vector3(half, deck / 2, 500));
        }

        public void Car(float x, float z, int paint)
        {
            Model("Car" + Paints[paint], V(x, 0, z), paint % 2 * 180);
            Solid(V(x - 45, 0, z + 95), V(x + 45, 52, z - 95), true);
            Solid(V(x - 40, 52, z + 40), V(x + 40, 80, z - 50), true);
            Under(V(x, 26, z), new Vector3(38, 26, 88));
        }

        /// An I-beam `height` tall.
        public void Pillar(float x, float y, float z, float height)
        {
            Model("Girder", V(x, y, z), 0, new Vector3(1, height / 100, 1));
            Solid(V(x - 20, y, z + 20), V(x + 20, y + height, z - 20), true);
            Under(V(x, y + height / 2, z), new Vector3(20, height / 2, 20));
        }

        /// A post with a shaded lamp on an arm over the way through.
        public void Lamp(float x, float z, float height)
        {
            var side = x > 0 ? -1 : 1;
            Box(V(x - 4, 0, z + 4), V(x + 4, height, z - 4), Surface.Plates);
            Trim(V(x - 9, 0, z + 9), V(x + 9, 14, z - 9), Surface.Concrete, Surface.Concrete, true);
            Trim(V(x, height - 4, z + 3), V(x + side * 46, height + 3, z - 3), Surface.Plates, Surface.Plates);
            Hang(V(x + side * 42, height - 15, z));
        }

        /// A lamp hanging from something at `at`.
        public void Hang(Vector3 at)
        {
            Model("Lamp", at);
            Light(at - Vector3.up * 22);
        }

        // ---- pictures on walls ----

        /// A picture `width` across on a wall facing `normal`, its middle at `at`.
        public void Picture(string name, Vector3 at, Vector3 normal, float width)
        {
            var look = Kit.I.Picture(name);
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            go.transform.SetPositionAndRotation(Moved(at) + turned * normal * 1.2f, turned * Quaternion.LookRotation(-normal));
            go.transform.localScale = new Vector3(width, width * look.mainTexture.height / look.mainTexture.width, 1) * times;
            go.AddComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = look;
            r.shadowCastingMode = ShadowCastingMode.Off;
        }

        /// Words on a wall facing `normal`, their middle at `at` and each letter `high`. Several lines are centred on one another.
        public GameObject Words(string words, Vector3 at, Vector3 normal, float high, Color colour, string font = "Head")
        {
            var go = Paint.Sign(words, font, colour);
            go.transform.SetParent(root, false);
            go.transform.SetPositionAndRotation(Moved(at) + turned * normal * 1.4f, turned * Quaternion.LookRotation(-normal, Mathf.Abs(normal.y) > 0.5f ? Vector3.forward : Vector3.up));
            go.transform.localScale = Vector3.one * (high * times);
            return go;
        }

        /// Rows of windows on a wall from `a` to `b` (flat), between two heights. A few are lit.
        public void Windows(Vector3 a, Vector3 b, Vector3 normal, float low, float high, int seed)
        {
            var random = new System.Random(seed);
            var length = Vector3.Distance(a, b);
            var columns = Mathf.FloorToInt(length / 150);
            for (var y = low; y < high; y += 140)
                for (var i = 0; i < columns; i++)
                {
                    var at = Vector3.Lerp(a, b, (i + 0.5f) / columns);
                    at.y = y;
                    if (random.NextDouble() < 0.12) continue;
                    Picture(random.NextDouble() < 0.28 ? "WindowLit" : "WindowDark", at, normal, 52);
                    var across = Vector3.Cross(Vector3.up, normal) * 32;
                    Trim(at - across + Vector3.down * 42, at + across + Vector3.down * 37 + normal * 6, Surface.Concrete, Surface.Concrete);
                }
        }

        /// Long grass between two corners, in clumps: only to look at.
        public void Tufts(Vector3 a, Vector3 b, int count, int seed)
        {
            var random = new System.Random(seed);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            for (var i = 0; i < count; i++)
            {
                var at = Moved(new Vector3(Some(a.x, b.x), a.y, Some(a.z, b.z)));
                for (var k = 0; k < 4; k++)
                {
                    var foot = at + new Vector3(Some(-26, 26), -1, Some(-26, 26));
                    var turn = Some(0, Mathf.PI);
                    var side = new Vector3(Mathf.Cos(turn), 0, Mathf.Sin(turn)) * Some(9, 17);
                    var up = Vector3.up * Some(9, 19);
                    Quad(tufts, foot - side, foot - side + up, foot + side + up, foot + side, Vector3.up, Vector2.zero, Vector2.one, Color.white, Color.white);
                }
            }
        }

        // ---- finishing ----

        /// Boxes are built flush with one another all over.
        void Separate()
        {
            var faces = flats.ConvertAll(f => new Parting.Face
            {
                pieces = new[] { f.patch.at.GetRange(f.from, f.count).ToArray() },
                normal = f.normal,
                // The pattern runs on from one to the next unless one's tilted, so the same stuff in the same shade can't be told apart.
                alike = f.level && f.patch.colours[f.from] == f.patch.colours[f.from + 1] ? System.Array.IndexOf(patches, f.patch) * 256 + (int)(f.patch.colours[f.from].r * 200) : -1 - f.from * 32 - System.Array.IndexOf(patches, f.patch),
            });
            var lifts = Parting.Lifts(faces, 0.25f * times);
            for (var i = 0; i < lifts.Length; i++)
                if (lifts[i] > 0)
                    for (var k = 0; k < flats[i].count; k++) flats[i].patch.at[flats[i].from + k] += flats[i].normal * lifts[i];
        }

        public void Finish()
        {
            Separate();
            for (var i = 0; i < patches.Length; i++) Show(((Surface)i).ToString(), patches[i], Kit.I.Picture(((Surface)i).ToString()), ShadowCastingMode.TwoSided);
            Show("Shade", shade, Kit.I.shade, ShadowCastingMode.Off);
            Show("Tufts", tufts, Kit.I.tuft, ShadowCastingMode.Off);
            foreach (var part in parts) part.Finish();
            Physics.SyncTransforms();
        }

        void Show(string name, Patch p, Material look, ShadowCastingMode shadows)
        {
            if (p.at.Count == 0) return;
            var mesh = new Mesh { name = name, indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(p.at);
            mesh.SetNormals(p.normals);
            mesh.SetUVs(0, p.uvs);
            mesh.SetColors(p.colours);
            mesh.SetTriangles(p.corners, 0);
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = look;
            r.shadowCastingMode = shadows;
        }
    }
}
