using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// A house at the end of an alley, white all over. It isn't on the way to anything. The door opens by itself.
    /// Inside it's a drawing, and there's nothing in your hands. Down in the basement there's somebody in the corner, and he
    /// has some questions. Then you're outside, and there's no house.
    public class WhiteHouse : MonoBehaviour
    {
        /// From the front step, looking in: x to the right, z inwards. The rooms' far walls, one after another, and the basement's floor.
        const float High = 130, First = 300, Second = 660, Third = 1020, Fourth = 1380, StairFoot = 1886, Corridor = 2440, End = 2960, Down = -304, Wall = 12;
        const float DoorWide = 30, DoorHigh = 112;
        /// How near the door you are when it opens, and how far off the street starts to go quiet.
        const float Opens = 330, Quiet = 820;
        /// How close he lets you come, how quickly he's there, how long each question hangs, and how long it's dark.
        const float TooClose = 215, Lunge = 0.2f, Each = 3.9f, Dark = 2.6f, Lit = 1.8f;
        /// How high up him you're made to look, how close he comes, and how often his eyes jump.
        const float Level = 100, Close = 32, Jump = 0.7f;
        const int Drawings = 4;
        static readonly Vector3[] Eyes = { new(-3.9f, 107, 7), new(2.6f, 107.6f, 7) };
        static readonly Vector3 Corner = new(-196, Down, End - 60);
        public static readonly string[] Questions = { "DO YOU KNOW WHAT DAY IT IS?", "WHEN DID YOU LAST GO OUTSIDE?", "WHEN DID YOU LAST SEE YOUR FRIENDS?", "WHEN DID YOU LAST SEE YOUR FAMILY?" };
        public const string Hallway = "THINGS HAVE BEEN DIFFICULT", Resolve = "SO LET'S TRY|SMALL VICTORIES", Morning = "1. UP AT A|REASONABLE HOUR", Exercise = "2. SOME EXERCISE", Noises = "IGNORED THE NOISES|DOWNSTAIRS", Busy = "3. STAYED BUSY", Again = "IGNORED THEM AGAIN";

        public enum Part { Shut, Open, Inside, Asked, Dark, Over }
        public Part Now { get; private set; }
        public bool Inside => Now is Part.Inside or Part.Asked or Part.Dark;
        /// He's got you: you can't walk off.
        public bool Held => Now is Part.Asked or Part.Dark;
        /// How far the music and the street have gone, 0..1.
        public float Hush { get; private set; }
        /// The question, and how much of it you can make out.
        public string Asking { get; private set; }
        public float Heard { get; private set; }

        Transform door, room, bricked;
        GameObject gone, far, near;
        Material[] eyes;
        readonly Texture2D[] scraps = new Texture2D[2 * Drawings];
        float since, untilNoise = 4, swing;
        Vector3 from;
        int asked = -1;

        /// Where it leaves you, and where the step was, with something lying on it.
        public static readonly Vector3 Pavement = V(Levels.HouseX + 190, 1, Levels.HouseZ), Step = V(Levels.HouseX + 40, 0, Levels.HouseZ);

        public static WhiteHouse Begin(Transform root)
        {
            var town = root.Find("Town");
            var house = new GameObject("White house").AddComponent<WhiteHouse>();
            house.transform.SetParent(town, false);
            house.transform.SetPositionAndRotation(V(Levels.HouseX, 0, Levels.HouseZ), Quaternion.Euler(0, -90, 0));
            house.bricked = town.Find("Bricked");
            house.bricked.gameObject.SetActive(false);
            house.Draw();
            Physics.SyncTransforms();
            return house;
        }

        Vector3 Local(Vector3 at) => transform.InverseTransformPoint(at);

        // ---- the drawing ----

        void Draw()
        {
            var s = Sketch.Begin("House", transform);
            Outside(s);
            Vector3 x = Vector3.right, y = Vector3.up, z = Vector3.forward;

            Room(s, 90, 0, High, 8, First);
            Room(s, 170, 0, High, First + Wall, Second);
            Room(s, 170, 0, High, Second + Wall, Third);
            Room(s, 170, 0, High, Third + Wall, Fourth);
            Through(s, 170, 0, High, First);
            Through(s, 170, 0, High, Second);
            Through(s, 170, 0, High, Third);
            Through(s, 170, 0, High, Fourth);
            // On the right as you go in, words run inwards; on the left, back the way you came.
            s.Write(Hallway, new(-88, 78, 160), z, y, 9);
            s.Write(Resolve, new(88, 78, 160), -z, y, 10);

            // One: a bed, a window, and an alarm clock that went off at a reasonable hour.
            s.Write(Morning, new(168, 88, 480), -z, y, 12);
            s.Block(new(-168, 0, 420), new(-70, 26, 610));
            s.Block(new(-168, 26, 572), new(-70, 62, 584));
            s.Block(new(-160, 26, 530), new(-84, 36, 568));
            s.Line(1, new(-70, 27, 520), new(-120, 27.5f, 512), new(-168, 27, 524));
            for (var k = 0; k < 4; k++) s.Line(0.8f, new(-150 + 22 * k, 27, 510), new(-146 + 24 * k, 27, 470), new(-154 + 24 * k, 27, 430));
            s.Block(new(-168, 0, 340), new(-120, 34, 390));
            s.Ring(new(-144, 46, 366), x, y, 9, 1.4f);
            s.Ring(new(-150, 57, 366), x, y, 3.4f);
            s.Ring(new(-138, 57, 366), x, y, 3.4f);
            s.Line(1.2f, new(-144, 46, 366), new(-144, 52, 366));
            s.Line(1.2f, new(-144, 46, 366), new(-139, 44, 366));
            Pane(s, new(-168, 88, 500), z, 34, 26);

            // Two: a treadmill. It's on a slight slope.
            s.Write(Exercise, new(168, 92, 830), -z, y, 12);
            s.Block(new(-150, 0, 760), new(-88, 12, 910));
            for (var k = 0; k < 6; k++) s.Line(0.8f, new(-144, 12.5f, 775 + 23 * k), new(-94, 12.5f, 775 + 23 * k));
            foreach (var e in new[] { -146, -92 })
            {
                s.Line(2.4f, new(e, 12, 894), new(e, 66, 902));
                s.Line(1.8f, new(e, 56, 900), new(e, 52, 846));
            }
            s.solid = false;
            s.Block(new(-148, 62, 896), new(-90, 80, 908));
            s.solid = true;
            s.Line(0.9f, new(-140, 70, 895), new(-128, 70, 895), new(-124, 76, 895), new(-118, 65, 895), new(-113, 70, 895), new(-98, 70, 895));
            s.Write(Noises, new(100, 60, Third - 2), x, y, 7, 1.1f);

            // Three: a desk, and something half finished on it.
            s.Write(Busy, new(168, 92, 1200), -z, y, 12);
            s.Block(new(-168, 38, 1130), new(-104, 43, 1290));
            foreach (var u in new[] { 1136, 1284 }) foreach (var e in new[] { -164, -108 }) s.Line(2, new(e, 0, u), new(e, 38, u));
            s.Block(new(-86, 0, 1190), new(-52, 24, 1226));
            s.Block(new(-56, 24, 1190), new(-52, 60, 1226));
            s.Sheet(new(-150, 43.6f, 1186), new(-150, 43.6f, 1236), new(-116, 43.6f, 1236), new(-116, 43.6f, 1186));
            s.Line(0.9f, new(-150, 43.8f, 1186), new(-150, 43.8f, 1236), new(-116, 43.8f, 1236), new(-116, 43.8f, 1186), new(-150, 43.8f, 1186));
            s.Line(1.4f, new(-112, 44, 1200), new(-107, 44, 1216));
            // On the paper on the desk, and on the ones pinned over it.
            s.Scribble(9, 1.2f, new(2, 0.1f, 2), new(-120, 44, 1211), new(-133, 44, 1211));
            s.Scribble(7, 1.2f, new(1, 0.1f, 2), new(-138, 44, 1202), new(-138, 44, 1220));
            for (var k = 0; k < 3; k++)
            {
                float mid = 1150 + 58 * k, foot = 62 + 9 * (k % 2);
                s.Line(0.9f, new(-168, foot, mid - 20), new(-168, foot + 48, mid - 20), new(-168, foot + 48, mid + 20), new(-168, foot, mid + 20), new(-168, foot, mid - 20));
                if (k == 2) s.Ring(new(-168, foot + 32, mid), z, y, 6, 0.9f); // not got to it yet
                else
                {
                    s.Scribble(9 + 9 * k, 1.1f, new(0.2f, 2, 2.4f), new(-167.5f, foot + 4, mid), new(-167.5f, foot + 30, mid));
                    s.Scribble(8 + 8 * k, 1.1f, new(0.2f, 2, 2), new(-167.5f, foot + 38, mid - 15), new(-167.5f, foot + 34, mid), new(-167.5f, foot + 38, mid + 15));
                }
            }
            s.Write(Again, new(100, 60, Fourth - 2), x, y, 7, 1.1f);

            // The way down.
            const int steps = 19;
            const float deep = (StairFoot - Fourth - Wall) / steps;
            for (var k = 0; k < steps; k++)
            {
                float z0 = Fourth + Wall + deep * k, top = -16 * (k + 1);
                s.Blank(new(-50, Down - 20, z0), new(50, top, z0 + deep));
                s.Line(1.2f, new(-50, top + 0.5f, z0 + deep), new(50, top + 0.5f, z0 + deep));
                foreach (var e in new[] { -49.5f, 49.5f }) s.Line(1, new(e, top + 16, z0), new(e, top + 0.5f, z0), new(e, top + 0.5f, z0 + deep));
            }
            foreach (var e in new[] { -1, 1 })
            {
                s.Blank(new(e * 50, Down - 20, Fourth + Wall), new(e * 62, High, StairFoot));
                s.Line(1.6f, new(e * 47, 34, Fourth + 20), new(e * 47, Down + 34, StairFoot - 10));
                s.Line(1.2f, new(e * 49.5f, High, Fourth + Wall), new(e * 49.5f, High, Fourth + 160), new(e * 49.5f, Down + 112, StairFoot));
            }
            s.Blank(new(-62, High, Fourth + Wall), new(62, High + Wall, Fourth + 160));
            s.solid = false; // the ceiling comes down with you
            s.Sheet(new(-50, High, Fourth + 160), new(50, High, Fourth + 160), new(50, Down + 112, StairFoot), new(-50, Down + 112, StairFoot));
            s.solid = true;
            s.Line(1.2f, new(-50, High, Fourth + 160), new(50, High, Fourth + 160));

            // A long way with nothing on the walls, and then a room with nothing in it.
            Room(s, 50, Down, 112, StairFoot, Corridor);
            Through(s, 250, Down, 190, Corridor, 34);
            Room(s, 250, Down, 190, Corridor + Wall, End);
            s.Blank(new(-262, Down, End), new(262, Down + 190, End + Wall));
            s.Finish();

            Doorway();
            Figure();
        }

        /// Four sides of a room, and the lines where they meet. The ends are separate.
        static void Room(Sketch s, float half, float floor, float high, float z0, float z1)
        {
            s.Blank(new(-half - Wall, floor - Wall, z0 - Wall), new(half + Wall, floor, z1 + Wall));
            s.Blank(new(-half - Wall, floor + high, z0 - Wall), new(half + Wall, floor + high + Wall, z1 + Wall));
            foreach (var e in new[] { -1, 1 }) s.Blank(new(e * half, floor, z0), new(e * (half + Wall), floor + high, z1));
            s.Edges(new(-half + 0.5f, floor + 0.5f, z0 + 0.5f), new(half - 0.5f, floor + high - 0.5f, z1 - 0.5f), 1.6f);
        }

        /// A wall across, with a way through the middle of it.
        static void Through(Sketch s, float half, float floor, float high, float z, float wide = DoorWide)
        {
            var top = floor + (floor < 0 ? 106 : DoorHigh);
            foreach (var e in new[] { -1, 1 }) s.Blank(new(e * wide, floor, z), new(e * (half + Wall), floor + high, z + Wall));
            s.Blank(new(-wide, top, z), new(wide, floor + high, z + Wall));
            foreach (var d in new[] { z - 0.5f, z + Wall + 0.5f }) s.Line(1.5f, new(-wide, floor, d), new(-wide, top, d), new(wide, top, d), new(wide, floor, d));
        }

        static void Pane(Sketch s, Vector3 middle, Vector3 across, float wide, float high)
        {
            var up = Vector3.up * high;
            across *= wide;
            s.Line(1.6f, middle - across - up, middle - across + up, middle + across + up, middle + across - up, middle - across - up);
            s.Line(1, middle - up, middle + up);
            s.Line(1, middle - across, middle + across);
        }

        /// The front of it: a child's drawing of a house, built.
        static void Outside(Sketch s)
        {
            const float half = 128, eaves = 152, ridge = 236, back = 158;
            foreach (var e in new[] { -1, 1 })
            {
                s.Blank(new(e * DoorWide, 0, -4), new(e * half, eaves, 8));
                s.solid = false;
                s.Sheet(new(e * (half + 8), eaves - 6, -16), new(0, ridge, -16), new(0, ridge, back), new(e * (half + 8), eaves - 6, back));
                s.solid = true;
                s.Line(2, new(e * (half + 3), eaves - 4, -17), new(0, ridge + 1, -17));
                s.Line(1.6f, new(e * half, 0, -5), new(e * half, eaves, -5));
                for (var k = 1; k < 5; k++) s.Line(0.9f, new(e * (half + 6) * k / 5, Mathf.Lerp(ridge, eaves - 6, k / 5f) + 0.8f, -14), new(e * (half + 6) * k / 5, Mathf.Lerp(ridge, eaves - 6, k / 5f) + 0.8f, back));
                Pane(s, new(e * 82, 78, -5), Vector3.right, 24, 26);
            }
            s.Blank(new(-DoorWide, DoorHigh, -4), new(DoorWide, eaves, 8));
            s.Sheet(new(-half, eaves, -4), new(0, ridge - 4, -4), new(half, eaves, -4));
            s.Line(1.4f, new(-half, eaves, -5), new(half, eaves, -5));
            s.Ring(new(0, 190, -5), Vector3.right, Vector3.up, 13, 1.4f);
            s.Line(1.2f, new(-DoorWide - 4, 0, -5), new(-DoorWide - 4, DoorHigh + 4, -5), new(DoorWide + 4, DoorHigh + 4, -5), new(DoorWide + 4, 0, -5));
            s.Block(new(-44, 0, -36), new(44, 6, -4));
            s.solid = false;
            s.Block(new(62, 190, 60), new(88, 262, 86), 1.6f);
            s.solid = true;
            s.Blank(new(-DoorWide, -4, -4), new(DoorWide, 0, 8));
        }

        /// The door, and the wall that's there once you've stopped looking at it.
        void Doorway()
        {
            var s = Sketch.Begin("Door", transform);
            s.transform.localPosition = new(-DoorWide, 0, 2);
            s.Block(new(0, 1, -2), new(2 * DoorWide, DoorHigh, 2), 1.4f);
            s.Ring(new(2 * DoorWide - 8, 54, -3.5f), Vector3.right, Vector3.up, 2.6f);
            foreach (var y in new[] { 16, 64 }) s.Line(1, new(12, y, -2.6f), new(12, y + 34, -2.6f), new(46, y + 34, -2.6f), new(46, y, -2.6f), new(12, y, -2.6f));
            s.Finish();
            door = s.transform;
            var wall = Sketch.Begin("No door", transform);
            wall.Blank(new(-88, 0.6f, 6), new(88, High - 0.6f, 11));
            wall.Finish();
            gone = wall.gameObject;
            gone.SetActive(false);
        }

        /// Him, as he stands in his corner and as he is up close: see blender/figure.py. The only thing in the house that isn't drawn.
        void Figure()
        {
            room = new GameObject("Room").transform;
            room.SetParent(transform, false);
            room.localPosition = Corner;
            GameObject Him(string which)
            {
                var him = Instantiate(Kit.I.Prop(which), room);
                foreach (var look in him.GetComponentsInChildren<Renderer>())
                {
                    look.sharedMaterial = Kit.I.black;
                    look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
                return him;
            }
            far = Him("FigureFar");
            near = Him("FigureNear");
            // His left is on your right.
            eyes = new[] { Eye(Eyes[0]), Eye(Eyes[1]) };
            for (var i = 0; i < scraps.Length; i++) scraps[i] = Scraps(i >= Drawings, i);
            near.SetActive(false);
        }

        /// Flat: a white scrap and a greyer one, either side of a thick black slit, torn a little differently every time they jump.
        /// `dim`: the one that's mostly in the dark.
        static Texture2D Scraps(bool dim, int seed)
        {
            const int size = 32;
            var chance = new System.Random(seed);
            float Any(float most) => ((float)chance.NextDouble() * 2 - 1) * most;
            var paint = new Texture2D(size, size, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
            // Half the time they meet over the top of the slit.
            float top = seed % 2 == 0 ? 0.72f : 1.5f, lean = Any(0.12f), a = 0, b = 0, c = 0;
            for (var y = 0; y < size; y++)
            {
                var v = (y + 0.5f) * 2 / size - 1;
                if (y % 2 == 0) (a, b, c) = (Any(0.07f), Any(0.07f), Any(0.07f));
                var edge = 0.9f * Mathf.Pow(Mathf.Max(0, 1 - v * v), 0.38f);
                var slit = 0.3f * Mathf.Sqrt(Mathf.Max(0, 1 - Mathf.Pow((v + 0.35f) / (top + 0.35f), 2)));
                for (var x = 0; x < size; x++)
                {
                    // The quad's seen from behind, so left is right.
                    float u = 1 - (x + 0.5f) * 2 / size - lean * v, k = (float)chance.NextDouble(), lit = 0;
                    if (v > -0.8f && u > slit + c / 2 && u < edge + a) lit = !dim ? k < 0.85f ? 0.95f : 0.75f : v > -0.45f && (u > 0.42f || v > 0.45f) ? v > 0.15f ? 0.78f : 0.5f : 0;
                    else if (v > -0.7f && v < 0.8f && u < -slit - c / 2 && u > -(edge + b) * 0.92f) lit = !dim ? k < 0.75f ? 0.68f : 0.5f : v > 0.6f ? 0.62f : k < 0.55f ? 0.2f : 0;
                    paint.SetPixel(x, y, lit > 0 ? new Color(lit, lit, lit, 1) : Color.clear);
                }
            }
            paint.Apply();
            return paint;
        }

        Material Eye(Vector3 at)
        {
            var eye = GameObject.CreatePrimitive(PrimitiveType.Quad);
            DestroyImmediate(eye.GetComponent<Collider>());
            eye.transform.SetParent(near.transform, false);
            eye.transform.localPosition = at;
            eye.transform.localScale = new(2.9f, 3.3f, 1);
            var look = eye.GetComponent<Renderer>();
            look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return look.material = new Material(Kit.I.paper);
        }

        // ---- the game's turn ----

        void Go(Part part)
        {
            Now = part;
            since = 0;
        }

        public void Tick(float dt)
        {
            since += dt;
            var player = Game.I.Player;
            var at = Local(player.State.position);
            var far = Movement.Flat(at).magnitude;
            Hush = Mathf.MoveTowards(Hush, Inside ? 1 : Now == Part.Over || at.y < -60 ? 0 : 1 - Mathf.InverseLerp(Opens * 0.8f, Quiet, far), dt * (Now == Part.Over ? 0.25f : 1));
            switch (Now)
            {
                case Part.Shut:
                    if (at.y > -60 && far < Opens)
                    {
                        Go(Part.Open);
                        Sfx.At("Groan", transform.position + Vector3.up * 60, 0.35f);
                    }
                    break;
                case Part.Open:
                    if (at.z > 70 && Mathf.Abs(at.x) < 90 && at.y > -20)
                    {
                        Go(Part.Inside);
                        door.gameObject.SetActive(false);
                        gone.SetActive(true);
                        Physics.SyncTransforms();
                        Sfx.Play("Thud", 0.5f);
                        player.Home = transform.TransformPoint(new(0, 1, 160));
                    }
                    break;
                case Part.Inside:
                    Noise(at, dt);
                    var way = Movement.Flat(at - Corner);
                    room.localRotation = Quaternion.LookRotation(way.normalized);
                    if (at.z > Corridor && way.magnitude < TooClose)
                    {
                        Go(Part.Asked);
                        from = room.position;
                        asked = -1;
                        Sfx.Play("Whoosh", 0.8f);
                        Sfx.Play("Scratch");
                        player.Shake(1);
                    }
                    break;
                case Part.Asked:
                    Ask(player);
                    break;
                case Part.Dark:
                    Game.I.Dark = 1;
                    if (since < Dark) break;
                    // Out.
                    Go(Part.Over);
                    Asking = null;
                    foreach (Transform piece in transform) piece.gameObject.SetActive(false);
                    bricked.gameObject.SetActive(true);
                    Physics.SyncTransforms();
                    Found.Put(WeaponKind.Knife, Step, "Hound");
                    player.Place(Pavement, -Mathf.PI / 2, -0.25f); // backwards, so you see what's left
                    player.Shove(new Vector3(260, 120, 0));
                    player.Shake(1);
                    Sfx.Play("Thud");
                    Sfx.Play("Hurt", 0.6f);
                    break;
                case Part.Over when since < Lit + 0.1f:
                    Game.I.Dark = Mathf.Clamp01(1 - since / Lit);
                    break;
            }
        }

        /// Something's moving about down there. It stops when you get to the bottom.
        void Noise(Vector3 at, float dt)
        {
            if (at.z > StairFoot || (untilNoise -= dt) > 0) return;
            untilNoise = Random.Range(3.5f, 8);
            Sfx.At(Random.value < 0.6f ? "Scratch" : "Thud", transform.TransformPoint(new(0, Down + 40, Mathf.Max(at.z + 260, StairFoot))), 0.8f, 0.2f);
        }

        /// Right up against you, and then one after another, with time to answer. You can't.
        void Ask(Player player)
        {
            var eye = player.Eye;
            player.Gaze(room.TransformPoint(new(0, Level, 0)), since < Lunge ? 0.35f : 0.12f);
            far.SetActive(false);
            near.SetActive(true);
            // Never quite as they were.
            var jump = new System.Random((int)(since / Jump));
            for (var i = 0; i < 2; i++) eyes[i].mainTexture = scraps[i * Drawings + jump.Next(Drawings)];
            // Straight at you, and there he stays: it's you who turns to face him.
            var close = eye.position + Movement.Flat(from - eye.position).normalized * Close + Vector3.down * Level;
            room.position = Vector3.Lerp(from, close, Mathf.Clamp01(since / Lunge));
            var look = Movement.Flat(eye.position - room.position);
            if (look.magnitude > 1) room.rotation = Quaternion.LookRotation(look.normalized);
            var t = since - 1.3f;
            var now = Mathf.FloorToInt(t / Each);
            if (t < 0) return;
            if (now >= Questions.Length)
            {
                Go(Part.Dark);
                Asking = null;
                Sfx.Play("Scratch", 0.6f);
                return;
            }
            if (now != asked)
            {
                asked = now;
                Asking = Questions[now];
                Sfx.Play("Whisper", 1, 0.04f);
            }
            var part = Mathf.Repeat(t, Each) / Each;
            Heard = Mathf.Clamp01(part * 5) * Mathf.Clamp01((0.86f - part) * 6);
        }

        /// Dev and tests: straight in, and down as far as you like.
        public void Enter(float inwards, float across = 0) => Game.I.Player.Place(transform.TransformPoint(new(across, inwards > StairFoot ? Down + 1 : 1, inwards)), -Mathf.PI / 2);

        void Update()
        {
            swing = Mathf.MoveTowards(swing, Now == Part.Open ? 1 : 0, Time.deltaTime / 1.7f);
            if (door) door.localRotation = Quaternion.Euler(0, -104 * Mathf.SmoothStep(0, 1, swing), 0);
        }
    }
}
