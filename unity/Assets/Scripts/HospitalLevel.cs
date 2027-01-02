using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Morrow General, next door to the tower, by daylight: the theatre you come round in, the hall everything opens off, the
    /// wards over it, and what's underneath. It goes round: up to the wards, down the laundry chute, along under the hall and
    /// back up into it. See Hospital for why.
    public static class Infirmary
    {
        /// The floor upstairs and the one downstairs, and the hall: half as wide as it is, and as long and high.
        public const float Up = 320, Down = -360, Half = 700, Long = 1800, High = 720;
        /// The galleries' edges, and how far along they come.
        const float Edge = 460, Near = -260, End = -1500;
        /// The gate in the basement, the chute, and the scanner.
        public static readonly Vector3 Gate = V(570, Down, -1516), Chute = V(-2190, Up, -940), Magnet = V(1340, Up, -1000);
        public const float Mouth = 70;
        /// The table you come round on, and the bed you come round in.
        public static readonly Vector3 Table = V(-1150, Up, 700), Bed = V(650, Up, 846);
        /// What's left of next door, and the corridor you're wheeled along, out of sight of everything.
        public static readonly Vector3 Ruin = V(9000, 0, 0), Passage = V(9000, 0, -3000);
        /// The bed nobody's to look in.
        public static readonly Vector3 Nine = V(-1830, Up, -1130);

        /// When somebody turns up, if they aren't here all along: see Hospital.
        public enum When { Always, Awake, Sealed, Pulling, Consultant, Leaving }

        public static readonly List<(int look, When when, Vector3 at)> Staff = Everybody();

        internal static Level Level() => new()
        {
            name = "MORROW GENERAL", air = "Hall", toll = "STAFF LOST", blurb = "You fell through the roof next door. Somebody found you, and was very kind about it. Visiting hours are over.",
            spawn = V(-1080, Up + 1, 640), exit = V(0, 0, -2330), way = null, leave = "THE AMBULANCE IS OUT AT THE FRONT. IT'S EXPECTING A HEART", done = "ONE HEART, BY HAND", errand = Hospital.Begin, locks = Hospital.Needs,
            hunters = Staff.ConvertAll(s => s.at).ToArray(), looks = Staff.ConvertAll(s => s.look).ToArray(),
            hearts = new[] { V(1530, 0, -1330), V(0, Up, -1750), V(-700, Down, -760) },
            rockets = new[] { V(-1420, 0, -380), V(1330, 0, -1080), V(-2080, Up, -660), V(-2260, Down, -1440), V(1080, Down, -2330), V(1690, Up, -560), V(-560, 0, -2700) },
            stops = new[]
            {
                V(0, Up + 1, 120), V(0, Up + 1, -150), V(0, 1, -1000), V(-1000, 1, -700), V(1000, 1, -1375), V(-860, Up + 1, -850), V(-2190, Down + 1, -1180), V(-100, Down + 1, -1250),
                V(590, Down + 1, -1200), V(650, Down + 1, -1760), V(850, Up + 1, -800), V(0, 1, -1960),
            },
            mood = new Mood
            {
                fog = new(0.78f, 0.86f, 0.8f), top = new(0.3f, 0.52f, 0.66f), cloud = new(1, 0.98f, 0.9f), sun = new(1, 0.93f, 0.76f), sunPower = 3.4f, sunWay = V(-0.34f, -0.9f, 0.62f),
                sky = new(0.64f, 0.69f, 0.7f), ground = new(0.56f, 0.55f, 0.49f), lamp = new(1, 0.98f, 0.9f), lampPower = 3.4f, lampRange = 620, near = 1500, far = 9000, hands = new(1, 1, 0.96f), wet = 0.25f,
            },
            chapel = true, build = Build,
        };

        /// Who works here, and where.
        static List<(int, When, Vector3)> Everybody()
        {
            var all = new List<(int, When, Vector3)>();
            void Some(int look, When when, params Vector3[] at) { foreach (var a in at) all.Add((look, when, a)); }
            const int medic = 12, sister = 24, surgeon = 25, porter = 26, gasser = 27, doctor = 28;
            // Round the table, once you're off it: you've only got a knife.
            Some(surgeon, When.Awake, V(-880, Up, 880), V(-1430, Up, 520));
            Some(gasser, When.Awake, V(-820, Up, 480));
            // Recovery, and the man who looks after your things.
            Some(sister, When.Always, V(-260, Up, 580));
            Some(surgeon, When.Always, V(140, Up, 720));
            Some(porter, When.Always, V(-320, Up, 130));
            // The galleries, and the hall.
            Some(sister, When.Always, V(-580, Up, -520), V(590, Up, -640));
            Some(gasser, When.Always, V(590, Up, -1360));
            Some(porter, When.Always, V(-330, 0, -1020), V(330, 0, -1480), V(60, 0, -1690));
            Some(sister, When.Always, V(300, 0, -760));
            Some(medic, When.Always, V(-420, 0, -1560));
            // Admissions, and the dispensary.
            Some(sister, When.Always, V(-1340, 0, -900));
            Some(porter, When.Always, V(-1080, 0, -420));
            Some(surgeon, When.Always, V(-880, 0, -980));
            Some(gasser, When.Always, V(1260, 0, -1180));
            Some(sister, When.Always, V(930, 0, -1625));
            Some(surgeon, When.Always, V(1180, 0, -1600));
            // The long ward.
            Some(sister, When.Always, V(-1140, Up, -820), V(-1560, Up, -880));
            Some(surgeon, When.Always, V(-1720, Up, -760));
            Some(medic, When.Always, V(-1920, Up, -850));
            Some(gasser, When.Always, V(-1400, Up, -960));
            Some(doctor, When.Consultant, V(-1830, Up, -1030));
            // Round the scanner.
            Some(surgeon, When.Always, V(1020, Up, -1340));
            Some(porter, When.Always, V(1600, Up, -700));
            Some(gasser, When.Always, V(1060, Up, -640));
            // Down the chute: the laundry, the cold room, and round to the gate.
            Some(porter, When.Always, V(-1620, Down, -1330), V(-960, Down, -860));
            Some(surgeon, When.Always, V(-1380, Down, -1060), V(-900, Down, -1380));
            Some(sister, When.Always, V(-1900, Down, -860));
            Some(surgeon, When.Always, V(-480, Down, -1120), V(160, Down, -1420));
            Some(gasser, When.Always, V(330, Down, -1120));
            Some(medic, When.Always, V(-150, Down, -1110));
            Some(porter, When.Always, V(600, Down, -1060));
            // The heart bank.
            Some(porter, When.Always, V(300, Down, -1650), V(905, Down, -1770), V(420, Down, -2310));
            Some(sister, When.Always, V(1060, Down, -2100), V(240, Down, -2050));
            Some(medic, When.Always, V(900, Down, -2310));
            Some(gasser, When.Always, V(660, Down, -2060));
            // When he shuts the doors, they're all in the hall.
            Some(porter, When.Sealed, V(-300, 0, -700), V(300, 0, -1300), V(-330, 0, -1420), V(120, 0, -1700));
            Some(surgeon, When.Sealed, V(-200, 0, -1100), V(400, 0, -1050), V(-600, 0, -1250));
            Some(sister, When.Sealed, V(-580, Up, -760), V(600, Up, -460), V(-580, Up, -1380));
            Some(gasser, When.Sealed, V(0, Up, -170), V(-480, 0, -1640));
            // And when they hear what you've switched on, they're all upstairs.
            Some(surgeon, When.Pulling, V(590, Up, -760), V(600, Up, -1180), V(590, Up, -900), V(620, Up, -500));
            Some(porter, When.Pulling, V(590, Up, -420), V(600, Up, -1260));
            Some(sister, When.Pulling, V(590, Up, -1420), V(590, Up, -340));
            Some(medic, When.Pulling, V(480, Up, -170));
            // Nobody gets out at the front without signing for it.
            Some(porter, When.Leaving, V(-420, 0, -2160), V(430, 0, -2200), V(250, 0, -2620));
            Some(sister, When.Leaving, V(-260, 0, -2560));
            return all;
        }

        // ---- building it ----

        /// A room that gets washed down: glazed tiles as high as anything might splash, and a rail along the top of them.
        static void Clean(LevelBuilder b, float x0, float x1, float y, float high, float z0, float z1, Surface floor, Surface? ceiling, params Way[] ways)
        {
            b.Room(x0, x1, y, high, z0, z1, floor, Surface.Plaster, ceiling, ways);
            foreach (var (side, from, to, face) in new[] { ('n', x0, x1, z0), ('f', x0, x1, z1), ('w', z1, z0, x0), ('e', z1, z0, x1) }) Dado(b, side, from, to, face, y, ways);
        }

        static void Dado(LevelBuilder b, char side, float from, float to, float face, float y, params Way[] ways)
        {
            const float tall = 78, thick = 2;
            void Run(float a, float c)
            {
                if (c - a < 2) return;
                foreach (var (low, high, out_, look) in new[] { (y, y + tall, thick, Surface.Mint), (y + tall, y + tall + 6, thick + 2.5f, Surface.White), (y, y + 9, thick + 2, Surface.Concrete) })
                {
                    var d = side is 'n' or 'e' ? face - out_ : face + out_;
                    if (side is 'n' or 'f') b.Trim(V(a, low, face), V(c, high, d), look, look);
                    else b.Trim(V(face, low, a), V(d, high, c), look, look);
                }
            }
            var mine = System.Array.FindAll(ways, w => w.side == side);
            System.Array.Sort(mine, (a, c) => a.at.CompareTo(c.at));
            foreach (var way in mine)
            {
                Run(from, way.at - way.wide / 2);
                from = way.at + way.wide / 2;
                // What's round the door.
                foreach (var s in new[] { -1, 1 })
                {
                    float at = way.at + s * way.wide / 2, by = side is 'n' or 'e' ? -4 : 4;
                    if (side is 'n' or 'f') b.Trim(V(at, y, face), V(at + s * 7, y + way.high + 7, face + by), Surface.White, Surface.White);
                    else b.Trim(V(face, y, at), V(face + by, y + way.high + 7, at + s * 7), Surface.White, Surface.White);
                }
                if (side is 'n' or 'f') b.Trim(V(way.at - way.wide / 2, y + way.high, face), V(way.at + way.wide / 2, y + way.high + 7, face + (side == 'n' ? -4 : 4)), Surface.White, Surface.White);
                else b.Trim(V(face, y + way.high, way.at - way.wide / 2), V(face + (side == 'e' ? -4 : 4), y + way.high + 7, way.at + way.wide / 2), Surface.White, Surface.White);
            }
            Run(from, to);
        }

        /// The bars across a hole in a wall that lets the sun in, and something to stop you going out of it. `along`: whether the
        /// wall runs along x; `face`: the middle of it.
        static void Glass(LevelBuilder b, bool along, float face, float from, float to, float low, float high, int across, int up)
        {
            void Bar(float a, float c, float y0, float y1, float deep)
            {
                if (along) b.Trim(V(a, y0, face + deep), V(c, y1, face - deep), Surface.White, Surface.White);
                else b.Trim(V(face - deep, y0, a), V(face + deep, y1, c), Surface.White, Surface.White);
            }
            for (var i = 0; i <= across; i++)
            {
                var at = Mathf.Lerp(from, to, i / (float)across);
                Bar(at - 2.5f, at + 2.5f, low, high, 4);
            }
            for (var k = 0; k <= up; k++)
            {
                var y = Mathf.Lerp(low, high, k / (float)up);
                Bar(from, to, y - 2, y + 2, 3);
            }
            if (along) b.Solid(V(from, low, face + 4), V(to, high, face - 4));
            else b.Solid(V(face - 4, low, from), V(face + 4, high, to));
        }

        /// Windows let into a wall that a room's left out on one side: piers between them, a sill and a lintel.
        static void Windows(LevelBuilder b, char side, float from, float to, float face, float y, float high, int count, float sill, float head)
        {
            const float T = Thick, pier = 44;
            var step = (to - from) / count;
            void Block(float a, float c, float y0, float y1)
            {
                var d = side is 'n' or 'e' ? face + T : face - T;
                if (side is 'n' or 'f') b.Box(V(a, y0, face), V(c, y1, d), Surface.Plaster, Surface.White, y0 <= y);
                else b.Box(V(face, y0, a), V(d, y1, c), Surface.Plaster, Surface.White, y0 <= y);
            }
            Block(from - T, to + T, y, y + sill);
            Block(from - T, to + T, y + head, y + high);
            for (var i = 0; i <= count; i++) Block(Mathf.Max(from - T, from + step * i - pier / 2), Mathf.Min(to + T, from + step * i + pier / 2), y + sill, y + head);
            for (var i = 0; i < count; i++) Glass(b, side is 'n' or 'f', side is 'n' or 'e' ? face + T / 2 : face - T / 2, from + step * i + pier / 2, from + step * (i + 1) - pier / 2, y + sill, y + head, 2, 3);
            Dado(b, side, from, to, face, y);
        }

        /// Steps going down ahead from `z`, or up towards you if you're at the foot of them.
        static void Flight(LevelBuilder b, float x0, float x1, float top, float z, int count, float rise, Surface look)
        {
            for (var k = 0; k < count; k++) b.Box(V(x0, top - rise * count, z), V(x1, top - rise * k, z - 32 * (k + 1)), look, look, false);
        }

        static void Rail(LevelBuilder b, Vector3 from, Vector3 to)
        {
            var along = to - from;
            var side = Vector3.Cross(Vector3.up, along.normalized) * 3;
            b.Solid(from - side, to + side + Vector3.up * 40, true);
            b.Trim(from - side * 1.3f + Vector3.up * 38, to + side * 1.3f + Vector3.up * 43, Surface.Veneer, Surface.Veneer);
            b.Trim(from - side * 0.5f + Vector3.up * 8, to + side * 0.5f + Vector3.up * 11, Surface.White, Surface.White);
            var count = Mathf.Max(2, Mathf.RoundToInt(along.magnitude / 26));
            for (var i = 0; i <= count; i++)
            {
                var at = Vector3.Lerp(from, to, i / (float)count);
                var r = i % 4 == 0 ? 2.6f : 1;
                b.Trim(at - new Vector3(r, 0, r), at + new Vector3(r, 39, r), Surface.White, Surface.White);
            }
        }

        static readonly Color Ink = new(0.05f, 0.16f, 0.12f), Gold = new(0.78f, 0.56f, 0.2f);

        static void Build(LevelBuilder b)
        {
            Grounds(b);
            Theatre(b);
            Atrium(b);
            Admissions(b);
            Dispensary(b);
            Ward(b);
            Chapel(b);
            Imaging(b);
            Basement(b);
            Front(b);
            NextDoor(b.Part("NextDoor"));
        }

        /// What you can see out of the windows.
        static void Grounds(LevelBuilder b)
        {
            void Lawn(float x0, float x1, float z0, float z1, params (Vector3, Vector3)[] holes) => b.Ground(V(x0, -42, z0), V(x1, -22, z1), Surface.Dirt, Surface.Grass, holes);
            Lawn(-5200, -1532, 3000, -5200, (V(Chute.x - Mouth - Thick, -60, -Chute.z + Mouth + Thick), V(Chute.x + Mouth + Thick, 0, -Chute.z - Mouth - Thick)));
            Lawn(-1532, 1800, 3000, 1050);
            Lawn(1800, 5200, 3000, -5200);
            Lawn(-1532, -740, -1120, -5200);
            Lawn(740, 1800, -1720, -5200);
            Lawn(-740, 740, -2850, -5200);
            for (var i = 0; i < 9; i++) b.Model(new[] { "TerraceA", "TerraceB", "TerraceC" }[i % 3], V(-3600 + 900 * i, -22, -4700), 0);
            foreach (var (x, z, size) in new[] { (-1750, -1620, 0.8f), (-2500, -1700, 1), (-2150, -2100, 0.9f), (1300, -2100, 0.9f), (1000, -1950, 0.7f), (2150, -1200, 1), (1500, 1400, 0.9f), (1150, 1300, 0.7f) }) b.Model("Pine", V(x, -22, z), x, size);
        }

        static void Theatre(LevelBuilder b)
        {
            const float x0 = -1560, x1 = -732, z0 = 1000, z1 = 400, high = 290;
            Clean(b, x0, x1, Up, high, z0, z1, Surface.Lino, Surface.White, new Way('e', 700, 130, 124));
            b.Thing("TheatreTable", Table, new(28, 38, 82));
            b.Model("TheatreLamp", Table + new Vector3(0, high - 30, 10), 20);
            b.Model("TheatreLamp", Table + new Vector3(-120, high - 20, 50), 160, 0.7f);
            b.Trim(V(Table.x - 9, Up + high - 30, 700), V(Table.x + 9, Up + high, 680), Surface.White, Surface.White);
            b.Light(Table + new Vector3(0, 150, 10), 0.8f);
            foreach (var (x, z) in new[] { (-1420, 880), (-880, 520), (-1420, 520), (-880, 880) }) b.Strip(V(x, Up + high, z), 90);
            b.Thing("DripStand", Table + new Vector3(-58, 0, -34), new(16, 76, 16));
            b.Thing("Monitor", Table + new Vector3(58, 0, -50), new(24, 54, 18), 200);
            b.Model("Cart", Table + new Vector3(-84, 0, 30), 70);
            b.Thing("Cabinet", V(-1540, Up, 560), new(28, 54, 20), 90);
            b.Model("LightBox", V(-1300, Up + 120, z1 + 3), 180);
            b.Model("LightBox", V(-1250, Up + 120, z1 + 3), 180);
            foreach (var x in new[] { -1530, -1500, -1470 }) b.Thing("Cabinet", V(x, Up, z1 + 18), new(22, 54, 28), 180);
            b.Thing("WardScreen", V(-960, Up, 930), new(84, 70, 8), 190);
            // For the ones who've come to watch: steps with a rail, along one side.
            for (var k = 0; k < 3; k++) b.Box(V(x0, Up, z0), V(x0 + 190 - 60 * k, Up + 34 * (k + 1), z0 - 360), Surface.Planks, Surface.Planks, k == 0);
            b.Words("TODAY", V(x0 + 2, Up + 200, 700), Vector3.right, 22, Ink);
            b.Words("L. DAY. ONE HEART\nSTANDING ROOM ONLY", V(x0 + 2, Up + 164, 700), Vector3.right, 13, Ink);
            b.Words("THEATRE ONE", V(-700 - 16 + 18, Up + 150, 700), Vector3.right, 16, Ink);

            // Recovery: curtains, and beds nobody's in.
            Clean(b, -700, 420, Up, 200, 900, 464, Surface.Lino, Surface.White, new Way('w', 700, 130, 124), new Way('f', 300, 110, 118), new Way('e', 700, 96, 114));
            foreach (var x in new[] { -520, -240, 40 })
            {
                b.Thing(x == -240 ? "TakenBed" : "WardBed", V(x, Up, 842), new(38, 30, 84));
                b.Thing("WardScreen", V(x + 120, Up, 830), new(84, 70, 10), 90);
                b.Model("DripStand", V(x - 40, Up, 866), x);
                b.Strip(V(x, Up + 200, 690));
            }
            b.Strip(V(320, Up + 200, 600));
            b.Thing("Gurney", V(-430, Up, 520), new(26, 36, 78), 84);
            b.Thing("Gurney", V(60, Up, 512), new(26, 36, 78), 97);
            b.Words("RECOVERY", V(-100, Up + 152, 466), Vector3.back, 20, Ink);
            b.Words("NONE SO FAR", V(-100, Up + 130, 466), Vector3.back, 9, Ink);

            // The nice room. It's the only one.
            b.Box(V(436, Up - Thick, 916), V(1016, Up, 448), Surface.Lino, Surface.Lino, false);
            b.Box(V(436, Up + 200, 916), V(1016, Up + 216, 448), Surface.White, Surface.White, false);
            b.Strip(V(620, Up + 200, 680));
            b.Strip(V(850, Up + 200, 680));
            var door = new Way('w', 700, 96, 114);
            b.Wall('n', 436, 1016, 900, Up, 200, Surface.Plaster);
            b.Wall('f', 436, 1016, 464, Up, 200, Surface.Plaster);
            b.Wall('w', 464, 900, 452, Up, 200, Surface.Plaster, door);
            Dado(b, 'n', 452, 1000, 900, Up);
            Dado(b, 'f', 452, 1000, 464, Up);
            Dado(b, 'w', 464, 900, 452, Up, door);
            Windows(b, 'e', 464, 900, 1000, Up, 200, 3, 40, 172);
            b.Thing("WardBed", Bed, new(38, 30, 84));
            b.Thing("Cabinet", Bed + new Vector3(-44, 0, 4), new(22, 54, 28));
            b.Model("Flowers", Bed + new Vector3(-44, 54, 4));
            b.Model("Balloons", V(930, Up, 530), 200);
            b.Model("DripStand", Bed + new Vector3(40, 0, -30), 40);
            b.Model("Chair", V(770, Up, 800), 250);
            b.Model("PosterHeart", V(560, Up + 60, 466), 180);
            b.Model("WallClock", V(860, Up + 140, 466), 180, 0.5f);
            b.Words("YOU'RE IN OUR HANDS", V(700, Up + 150, 466), Vector3.back, 13, Ink);

            // Where your things are.
            Clean(b, -420, 420, Up, 200, 432, 32, Surface.Lino, Surface.White, new Way('n', 300, 110, 118), new Way('f', 0, 160, 130));
            b.Box(V(-250, Up, 380), V(-210, Up + 42, 60), Surface.Veneer, Surface.Veneer);
            foreach (var z in new[] { 330, 196, 70 }) b.Thing("PropertyShelf", V(-402, Up, z), new(130, 90, 24), 90);
            b.Thing("PropertyShelf", V(-70, Up, 416), new(130, 90, 24));
            b.Words("PATIENTS' PROPERTY", V(150, Up + 160, 430), Vector3.forward, 18, Ink);
            b.Words("WHAT YOU CAN'T TAKE WITH YOU", V(150, Up + 140, 430), Vector3.forward, 8, Ink);
            foreach (var (x, z) in new[] { (-310, 230), (-20, 230), (270, 230) }) b.Strip(V(x, Up + 200, z));
            b.Thing("Seats", V(330, Up, 60), new(120, 34, 30), 180, 0.5f);
        }

        static void Atrium(LevelBuilder b)
        {
            const float T = Thick;
            var hole = (V(480, -30, -300), V(Half, 10, -940));
            b.Ground(V(-Half - T, -24, T), V(Half + T, 0, -Long - T), Surface.Plaster, Surface.Marble, hole);
            // Below the galleries, and above.
            Way doors = new('f', 0, 420, 230), waiting = new('w', -700, 220, 150), pills = new('e', -1375, 130, 130), ward = new('w', -850, 140, 130), chapel = new('w', Penitent.Mouth, Penitent.Wide, 130), scan = new('e', -800, 140, 130), view = new('e', -1200, 300, 250), desk = new('n', 0, 160, 130);
            foreach (var (side, from, to, face) in new[] { ('n', -Half - T, Half + T, 0f), ('f', -Half - T, Half + T, -Long), ('w', -Long, 0f, -Half), ('e', -Long, 0f, Half) })
            {
                b.Wall(side, from, to, face, 0, Up - 24, Surface.Plaster, doors, waiting, pills);
                Dado(b, side, side is 'n' or 'f' ? -Half : from, side is 'n' or 'f' ? Half : to, face, 0, doors, waiting, pills);
                if (side == 'f') continue;
                b.Wall(side, from, to, face, Up - 24, 24, Surface.Plaster);
                b.Wall(side, from, to, face, Up, High - Up, Surface.Plaster, ward, chapel, scan, view, desk);
                Dado(b, side, side == 'n' ? -Half : End, side == 'n' ? Half : to, face, Up, ward, chapel, scan, view, desk);
            }
            // The front's nearly all glass.
            b.Box(V(-Half - T, Up - 24, -Long), V(Half + T, Up + 40, -Long - T), Surface.Plaster, Surface.White, false);
            b.Box(V(-Half - T, High - 30, -Long), V(Half + T, High, -Long - T), Surface.Plaster, Surface.White, false);
            foreach (var s in new[] { -1, 1 }) b.Box(V(s * (Half + T), Up + 40, -Long), V(s * 560, High - 30, -Long - T), Surface.Plaster, Surface.White, false);
            Glass(b, true, -Long - 8, -560, 560, Up + 40, High - 30, 8, 4);
            foreach (var x in new[] { -280, 0, 280 }) b.Trim(V(x - 9, Up + 40, -Long + 6), V(x + 9, High - 30, -Long - T), Surface.Plaster, Surface.Plaster);
            b.Words("MORROW GENERAL", V(0, Up + 8, -Long + 1), Vector3.back, 34, Gold);
            b.Words("WAY OUT", V(0, 250, -Long + 1), Vector3.back, 20, Ink);
            // A ledge over the doors, if you can get to it.
            b.Box(V(-230, Up - 24, -1690), V(230, Up, -Long), Surface.White, Surface.Marble, false);

            // A roof you can see the sky through, and can't go through.
            b.Solid(V(-Half - T, High, T), V(Half + T, High + 40, -Long - T));
            for (var x = -600; x <= 600; x += 200) b.Trim(V(x - 5, High - 14, 0), V(x + 5, High + 4, -Long), Surface.White, Surface.White);
            for (var z = 0; z >= -Long; z -= 180) b.Trim(V(-Half, High - 26, z + 7), V(Half, High + 4, z - 7), Surface.White, Surface.White);

            // The galleries, on columns.
            b.Box(V(-Half, Up - 24, 0), V(Half, Up, Near), Surface.Plaster, Surface.Lino, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * Half, Up - 24, Near), V(s * Edge, Up, End), Surface.Plaster, Surface.Lino, false);
                b.Trim(V(s * (Edge - 6), Up - 30, Near), V(s * (Edge + 2), Up + 3, End - 5), Surface.White, Surface.White);
                Rail(b, V(s * (Edge + 6), Up, Near - 4), V(s * (Edge + 6), Up, End + 4));
                Rail(b, V(s * (Edge + 6), Up, End + 6), V(s * (Half - 4), Up, End + 6));
                Rail(b, V(s * 150, Up, Near + 6), V(s * (Edge + 6), Up, Near + 6));
                foreach (var z in new[] { -272, -680, -1090, -1490 })
                {
                    b.Box(V(s * (Edge + 14) - 15, 0, z + 15), V(s * (Edge + 14) + 15, Up - 24, z - 15), Surface.Mint, Surface.White);
                    b.Trim(V(s * (Edge + 14) - 21, 0, z + 21), V(s * (Edge + 14) + 21, 20, z - 21), Surface.Marble, Surface.Marble, true);
                    b.Trim(V(s * (Edge + 14) - 21, Up - 44, z + 21), V(s * (Edge + 14) + 21, Up - 24, z - 21), Surface.White, Surface.White);
                }
                foreach (var z in new[] { -400, -900, -1350 }) b.Strip(V(s * 590, Up - 24, z));
                b.Thing("Palm", V(s * 380, 0, -1680), new(44, 60, 44), 40 * s);
                b.Thing("Palm", V(s * 250, 0, -560), new(44, 60, 44), 100 * s);
                b.Thing("Seats", V(s * 250, 0, -1560), new(36, 34, 240), 90 * s);
            }
            b.Trim(V(-Half, Up - 30, Near + 2), V(Half, Up + 3, Near - 5), Surface.White, Surface.White);
            // The stairs up, and the stairs down that nobody mentions.
            Flight(b, -144, 144, Up, Near, 20, 16, Surface.Marble);
            foreach (var s in new[] { -1, 1 })
            {
                var turn = Quaternion.LookRotation(new Vector3(0, -Up, 640), Vector3.up);
                b.Slab(V(s * 147, Up / 2 + 46, Near - 320), new(8, 7, 716), turn, Surface.Veneer, Surface.Veneer);
                b.Slab(V(s * 147, Up / 2 + 8, Near - 320), new(7, 44, 716), turn, Surface.White, Surface.White);
                b.Box(V(s * 140, 0, Near - 636), V(s * 162, 62, Near - 662), Surface.Marble, Surface.Marble);
            }
            Flight(b, 480, Half, 0, -300, 20, 18, Surface.Lino);
            Rail(b, V(474, 0, -310), V(474, 0, -944));
            Rail(b, V(478, 0, -946), V(Half - 2, 0, -946));
            b.Words("NO PUBLIC ACCESS\nNO PRIVATE ACCESS EITHER", V(Half - 3, 150, -420), Vector3.left, 13, Ink);

            b.Model("InHands", V(0, 0, -1240));
            b.Solid(V(-78, 0, -1190), V(78, 64, -1290));
            b.Solid(V(-52, 64, -1206), V(52, 250, -1274));
            foreach (var (x, z, yaw) in new[] { (-540, -1180, 20), (430, -1250, 100), (-200, -760, 70) }) b.Thing("Gurney", V(x, 0, z), new(40, 36, 40), yaw);
            b.Model("Directory", V(-330, 90, -1), 0);
            b.Model("PosterMan", V(-699, Up + 60, -1060), 90);
            b.Model("PosterHeart", V(-699, Up + 60, -620), 90);
            b.Model("PosterHeart", V(330, 60, -1), 0);
            foreach (var (words, x, y, z, way) in new[]
            {
                ("LONG WARD", -699f, Up + 152f, -850f, Vector3.right), ("CHAPEL", -699f, Up + 152f, Penitent.Mouth, Vector3.right), ("IMAGING", 699f, Up + 152f, -800f, Vector3.left), ("ADMISSIONS", -699f, 172f, -700f, Vector3.right), ("DISPENSARY", 699f, 152f, -1375f, Vector3.left),
            }) b.Words(words, V(x, y, z), way, 18, Ink);
            b.Words("THEATRES", V(0, Up + 152, -1), Vector3.forward, 18, Ink);
        }

        /// Where you wait. Some of them have been very good about it.
        static void Admissions(LevelBuilder b)
        {
            const float x0 = -1500, x1 = -732, z0 = -300, z1 = -1060;
            var door = new Way('e', -700, 220, 150);
            b.Box(V(x0 - Thick, -Thick, z0 + Thick), V(x1 + Thick, 0, z1 - Thick), Surface.Lino, Surface.Lino, false);
            b.Box(V(x0 - Thick, 270, z0 + Thick), V(x1 + Thick, 286, z1 - Thick), Surface.White, Surface.White, false);
            b.Wall('n', x0 - Thick, x1 + Thick, z0, 0, 270, Surface.Plaster);
            b.Wall('w', z1, z0, x0, 0, 270, Surface.Plaster);
            b.Wall('e', z1 - Thick, z0 + Thick, x1, 0, 270, Surface.Plaster, door);
            Dado(b, 'n', x0, x1, z0, 0);
            Dado(b, 'w', z1, z0, x0, 0);
            Dado(b, 'e', z1, z0, x1, 0, door);
            Windows(b, 'f', x0, x1, z1, 0, 270, 4, 44, 224);
            b.Thing("Reception", V(-1390, 0, -640), new(60, 46, 320), 90);
            b.Thing("OfficeChair", V(-1450, 0, -600), new(24, 40, 24), 90);
            b.Model("Telephone", V(-1384, 46, -560), 90);
            b.Words("NOW SERVING 7", V(x0 + 2, 190, -640), Vector3.right, 24, Ink);
            b.Words("NEXT, PLEASE", V(x0 + 2, 158, -640), Vector3.right, 11, Ink);
            b.Model("WallClock", V(x0 + 2, 200, -900), 90);
            for (var row = 0; row < 3; row++)
                for (var i = 0; i < 6; i++)
                {
                    float x = -1160 + 120 * row, z = -400 - 30 * i - (i > 2 ? 380 : 0);
                    if ((row * 5 + i * 3) % 7 == 2) continue;
                    if ((row * 2 + i) % 3 == 0) b.Model("Waited", V(x, 0, z), -90 + 9 * ((i * 7 + row) % 3 - 1));
                    else b.Model("Chair", V(x, 0, z), -90 + 12 * ((i * 5 + row) % 3 - 1));
                    b.Solid(V(x - 11, 0, z + 11), V(x + 11, 34, z - 11));
                }
            b.Thing("Cooler", V(-760, 0, -400), new(16, 58, 16), -90);
            b.Model("PosterMan", V(-1100, 60, z0 - 1), 0);
            b.Model("PosterGap", V(-950, 60, z0 - 1), 0);
            foreach (var (x, z) in new[] { (-1300, -450), (-1300, -860), (-980, -680) }) b.Strip(V(x, 270, z));
        }

        static void Dispensary(LevelBuilder b)
        {
            const float x0 = 732, x1 = 1400, z0 = -1000, z1 = -1700;
            Way door = new('w', -1375, 130, 130), back = new('e', -1330, 70, 104);
            b.Box(V(x0 - Thick, -Thick, z0 + Thick), V(x1 + Thick, 0, z1 - Thick), Surface.Lino, Surface.Lino, false);
            b.Box(V(x0 - Thick, 240, z0 + Thick), V(x1 + Thick, 256, z1 - Thick), Surface.White, Surface.White, false);
            b.Wall('n', x0 - Thick, x1 + Thick, z0, 0, 240, Surface.Plaster);
            b.Wall('w', z1 - Thick, z0 + Thick, x0, 0, 240, Surface.Plaster, door);
            b.Wall('e', z1 - Thick, z0 + Thick, x1, 0, 240, Surface.Plaster, back);
            Dado(b, 'n', x0, x1, z0, 0);
            Dado(b, 'w', z1, z0, x0, 0, door);
            Dado(b, 'e', z1, z0, x1, 0, back);
            Windows(b, 'f', x0, x1, z1, 0, 240, 4, 44, 200);
            foreach (var (x, z, yaw) in new[] { (960, -1120, -90), (960, -1230, -90), (1110, -1120, 90), (1110, -1230, 90), (1260, -1260, -90), (1000, -1480, 0), (1130, -1480, 0) }) b.Thing("PillRack", V(x, 0, z), new(100, 88, 18), yaw);
            b.Thing("PillRack", V(1376, 0, -1180), new(100, 88, 18), -90);
            // One that's been pulled out from the wall, and put nearly back.
            b.Thing("PillRack", V(1352, 0, -1408), new(100, 88, 18), -80);
            b.Box(V(820, 0, -1560), V(1040, 42, -1590), Surface.Veneer, Surface.Veneer);
            b.Words("ONE OF EACH", V(1066, 190, z0 - 2), Vector3.forward, 20, Ink);
            b.Words("FOUR TIMES A DAY", V(1066, 166, z0 - 2), Vector3.forward, 10, Ink);
            foreach (var (x, z) in new[] { (900, -1375), (1200, -1375), (1040, -1180), (1250, -1600) }) b.Strip(V(x, 240, z));
            Clean(b, 1432, 1640, 0, 150, -1250, -1420, Surface.Concrete, Surface.Ceiling, new Way('w', -1330, 70, 104));
            b.Thing("Shelf", V(1620, 0, -1335), new(160, 84, 30), -90, 0.66f);
            b.Light(V(1540, 120, -1330), 0.6f);
        }

        static void Ward(LevelBuilder b)
        {
            const float x0 = -2000, x1 = -732, z0 = -500, z1 = -1200, high = 250;
            Way door = new('e', -850, 140, 130), office = new('w', -850, 120, 118);
            b.Box(V(x0 - Thick, Up - Thick, z0 + Thick), V(x1 + Thick, Up, z1 - Thick), Surface.Lino, Surface.Lino, false);
            b.Box(V(x0 - Thick, Up + high, z0 + Thick), V(x1 + Thick, Up + high + Thick, z1 - Thick), Surface.White, Surface.White, false);
            b.Wall('n', x0 - Thick, x1 + Thick, z0, Up, high, Surface.Plaster);
            b.Wall('w', z1 - Thick, z0 + Thick, x0, Up, high, Surface.Plaster, office);
            b.Wall('e', z1 - Thick, z0 + Thick, x1, Up, high, Surface.Plaster, door);
            Dado(b, 'n', x0, x1, z0, Up);
            Dado(b, 'w', z1, z0, x0, Up, office);
            Dado(b, 'e', z1, z0, x1, Up, door);
            Windows(b, 'f', x0, x1, z1, Up, high, 8, 40, 218);
            for (var i = 0; i < 8; i++)
            {
                var x = -810 - 146 * i;
                var at = V(x, Up, z0 - 56);
                b.Thing(i % 3 == 1 ? "TakenBed" : "WardBed", at, new(38, 30, 84));
                b.Words($"{i + 10}", V(x, Up + 120, z0 - 2), Vector3.forward, 12, Ink);
                if (i % 2 == 0) b.Thing("WardScreen", V(x - 73, Up, z0 - 60), new(84, 70, 10), 90);
                if (i < 7 && i % 3 != 0) b.Model("DripStand", V(x + 34, Up, z0 - 26), 50 * i);
                // On the side with the windows: one to eight, and then his.
                var far = V(x, Up, z1 + 56);
                if (i == 7) continue;
                b.Thing(i % 4 == 2 ? "TakenBed" : "WardBed", far, new(38, 30, 84), 180);
                if (i % 2 == 1) b.Thing("WardScreen", V(x - 73, Up, z1 + 60), new(84, 70, 10), 90);
            }
            // Bed nine's behind a screen of its own.
            b.Thing("WardScreen", V(Nine.x + 80, Up, -1130), new(84, 70, 10), 90);
            b.Words("NINE", V(Nine.x, Up + 234, z1 + 2), Vector3.back, 13, Ink);
            foreach (var x in new[] { -900, -1250, -1600, -1900 })
            {
                b.Strip(V(x, Up + high, -850));
                b.Thing("Gurney", V(x - 60, Up, x == -1250 ? -900 : -790), new(26, 36, 78), 90 + x % 17);
            }
            b.Words("QUIET", V(x0 + 2, Up + 176, -850), Vector3.right, 24, Ink);
            b.Words("THEY'RE PRETENDING TO BE ASLEEP", V(x0 + 2, Up + 152, -850), Vector3.right, 8, Ink);

            // Sister's office, and a hole for the sheets.
            const float o0 = -2400, o1 = -2032, n = -600, f = -1100;
            float c0 = Chute.x - Mouth, c1 = Chute.x + Mouth, cz = -Chute.z;
            b.Ground(V(o0 - Thick, Up - Thick, n + Thick), V(o1 + Thick, Up, f - Thick), Surface.Plaster, Surface.Lino, (V(c0, Up - 60, cz + Mouth), V(c1, Up + 10, cz - Mouth)));
            b.Box(V(o0 - Thick, Up + 180, n + Thick), V(o1 + Thick, Up + 196, f - Thick), Surface.Ceiling, Surface.Ceiling, false);
            var way = new Way('e', -850, 120, 118);
            b.Wall('n', o0 - Thick, o1 + Thick, n, Up, 180, Surface.Plaster);
            b.Wall('f', o0 - Thick, o1 + Thick, f, Up, 180, Surface.Plaster);
            b.Wall('w', f, n, o0, Up, 180, Surface.Plaster);
            b.Wall('e', f, n, o1, Up, 180, Surface.Plaster, way);
            foreach (var (side, from, to, face) in new[] { ('n', o0, o1, n), ('f', o0, o1, f), ('w', f, n, o0), ('e', f, n, o1) }) Dado(b, side, from, to, face, Up, way);
            b.Thing("OfficeDesk", V(-2320, Up, -700), new(72, 32, 36), 90);
            b.Thing("OfficeChair", V(-2360, Up, -710), new(24, 40, 24), 80);
            b.Thing("LinenCart", V(-2080, Up, -1040), new(52, 46, 32), 90);
            b.Strip(V(-2210, Up + 180, -760));
            foreach (var s in new[] { -1, 1 })
            {
                b.Trim(V(Chute.x + s * Mouth, Up, cz + Mouth + 8), V(Chute.x + s * (Mouth + 8), Up + 5, cz - Mouth - 8), Surface.Hazard, Surface.Hazard);
                b.Trim(V(c0, Up, cz + s * Mouth), V(c1, Up + 5, cz + s * (Mouth + 8)), Surface.Hazard, Surface.Hazard);
                // All the way down.
                b.Box(V(Chute.x + s * Mouth, -44, cz + Mouth + Thick), V(Chute.x + s * (Mouth + Thick), Up - Thick, cz - Mouth - Thick), Surface.Plates, Surface.Plates, false);
                b.Box(V(c0, -44, cz + s * Mouth), V(c1, Up - Thick, cz + s * (Mouth + Thick)), Surface.Plates, Surface.Plates, false);
            }
            b.Words("LINEN", V(Chute.x, Up + 130, f + 2), Vector3.back, 20, Ink);
            b.Words("NO PATIENTS. AGAIN", V(Chute.x, Up + 110, f + 2), Vector3.back, 8, Ink);
        }

        /// A corridor to a chapel, and the wall they put across it. There's nothing behind that but paint: see Penitent.
        static void Chapel(LevelBuilder b)
        {
            const float end = Penitent.End, z0 = Penitent.Near, z1 = Penitent.Side, high = 200, x1 = end - Thick - 2;
            Way mouth = new('e', Penitent.Mouth, Penitent.Wide, 130), through = new('w', Penitent.Mouth, z0 - z1, high);
            b.Room(end, -732, Up, high, z0, z1, Surface.Lino, Surface.Plaster, Surface.White, mouth, through);
            Dado(b, 'n', end, -732, z0, Up);
            Dado(b, 'f', end, -732, z1, Up);
            Dado(b, 'e', z1, z0, -732, Up, mouth);
            Dado(b, 'w', z1, z0, end, Up);
            b.Trim(V(end, Up, z0), V(x1, Up + high, z1), Surface.Plaster, Surface.Plaster, true);
            b.Strip(V(-850, Up + high, Penitent.Mouth));
            b.Strip(V(-1150, Up + high, Penitent.Mouth));
            b.Thing("Seats", V(-980, Up, z0 - 18), new(120, 34, 30), 180, 0.5f);
            b.Words("PLEASE TURN OFF YOUR BLEEPER", V(-1120, Up + 140, z0 - 2), Vector3.forward, 9, Ink);

            // No chapel either. Only the walls to bump into are here: what you see of it is white, and Penitent's.
            b.Room(Penitent.Far, x1, Up, Penitent.High, Penitent.Wall, z1, Surface.Plaster, Surface.Plaster, Surface.Plaster, new Way('e', Penitent.Mouth, z0 - z1, high));
        }

        static void Imaging(LevelBuilder b)
        {
            const float x0 = 732, x1 = 1760, z0 = -480, z1 = -1500, high = 330;
            Clean(b, x0, x1, Up, high, z0, z1, Surface.Lino, Surface.White, new Way('w', -800, 140, 130), new Way('w', -1200, 300, 250));
            // A sill to get over, and a rail to hold on to.
            b.Box(V(Half - 2, Up, -1050), V(x0 + 2, Up + 34, -1350), Surface.Plaster, Surface.White);
            b.Model("Scanner", Magnet, -90);
            b.Solid(Magnet + new Vector3(-58, 0, -94), Magnet + new Vector3(58, 46, 94), true);
            b.Solid(Magnet + new Vector3(-58, 104, -94), Magnet + new Vector3(58, 158, 94), true);
            foreach (var s in new[] { -1, 1 }) b.Solid(Magnet + new Vector3(-58, 46, s * 94), Magnet + new Vector3(58, 104, s * 34), true);
            b.Solid(Magnet + new Vector3(-150, 0, -17), Magnet + new Vector3(-58, 51, 17), true);
            // What's round it on the floor: how near you may come with a belt on.
            foreach (var r in new[] { 250f, 340f })
                for (var k = 0; k < 28; k++)
                {
                    var a = k * Mathf.PI * 2 / 28;
                    var at = Magnet + new Vector3(Mathf.Cos(a) * r, 0.4f, Mathf.Sin(a) * r);
                    b.Slab(at, new(r * 0.13f, 0.8f, 7), Quaternion.Euler(0, 90 - a * Mathf.Rad2Deg, 0), Surface.Hazard, Surface.Hazard);
                }
            // The desk it's worked from.
            b.Thing("OfficeDesk", V(900, Up, -560), new(72, 32, 36));
            b.Thing("Monitor", V(960, Up, -540), new(24, 54, 18), 160);
            b.Thing("Generator", V(1640, Up, -1400), new(130, 78, 62), 90);
            b.Model("LightBox", V(1000, Up + 110, z0 - 2));
            b.Model("LightBox", V(1050, Up + 110, z0 - 2));
            b.Model("LightBox", V(1100, Up + 110, z0 - 2));
            b.Thing("WardScreen", V(900, Up, -1400), new(84, 70, 10), 160);
            b.Thing("Gurney", V(1180, Up, -1420), new(26, 36, 78), 80);
            b.Thing("WardBed", V(1700, Up, -900), new(38, 30, 84));
            b.Words("IT'S ALWAYS ON", V(x1 - 2, Up + 220, -1000), Vector3.left, 30, Ink);
            b.Words("IT'S JUST NOT ALWAYS ON VERY MUCH", V(x1 - 2, Up + 190, -1000), Vector3.left, 11, Ink);
            foreach (var (x, z) in new[] { (900, -700), (900, -1200), (1340, -620), (1340, -1380), (1640, -1000) }) b.Strip(V(x, Up + high, z));
        }

        static void Basement(LevelBuilder b)
        {
            const float T = Thick, low = Down, lid = Down + 220;
            // Down the stairs, and along to the gate.
            Way cold = new('w', -1250, 120, 118), gate = new('f', Gate.x, 150, 140);
            b.Box(V(480 - T, low - T, -300 + T), V(Half + T, low, End - T), Surface.Concrete, Surface.Slabs, false);
            b.Box(V(480 - T, lid, -972), V(Half + T, -24, End - T), Surface.Mint, Surface.Concrete, false);
            b.Wall('n', 480 - T, Half + T, -300, low, 336, Surface.Mint);
            b.Wall('w', End - T, -300, 480, low, 336, Surface.Mint, cold);
            b.Wall('e', End - T, -300, Half, low, 336, Surface.Mint);
            b.Wall('f', 480, Half, End, low, 220, Surface.Mint, gate);
            b.Strip(V(590, lid, -1050));
            b.Strip(V(590, lid, -1380));
            b.Words("DISPATCH", V(Gate.x, low + 172, End + 2), Vector3.back, 22, Color.white * 0.9f);
            b.Words("COLD ROOM", V(482, low + 140, -1250), Vector3.right, 12, Color.white * 0.9f);
            b.Thing("Gurney", V(660, low, -1130), new(26, 36, 78), 4);

            // The laundry: wet, hot and loud.
            const float l0 = -2340, l1 = -652, ln = -700, lf = -1500, lh = 300;
            float c0 = Chute.x - Mouth, c1 = Chute.x + Mouth, cz = -Chute.z;
            b.Box(V(l0 - T, low - T, ln + T), V(l1 + T, low, lf - T), Surface.Concrete, Surface.Slabs, false);
            b.Ground(V(l0 - T, low + lh, ln + T), V(l1 + T, low + lh + T, lf - T), Surface.Concrete, Surface.Concrete, (V(c0, low + lh - 20, cz + Mouth), V(c1, 0, cz - Mouth)));
            b.Wall('n', l0 - T, l1 + T, ln, low, lh, Surface.Mint);
            b.Wall('f', l0 - T, l1 + T, lf, low, lh, Surface.Mint);
            b.Wall('w', lf, ln, l0, low, lh, Surface.Mint);
            var along = new Way('e', -1250, 130, 122);
            b.Wall('e', lf, ln, l1, low, lh, Surface.Mint, along);
            for (var i = 0; i < 7; i++)
            {
                var x = -1960 + 180 * i;
                b.Thing("Washer", V(x, low, ln - 32), new(66, 84, 54), 180);
                if (i < 6) b.Thing("Washer", V(x + 40, low, lf + 30), new(66, 84, 54));
                b.Model("Pipes", V(x, low + 200, ln - 20), 0);
            }
            foreach (var (x, z) in new[] { (-1750, -1080), (-1480, -1230), (-1180, -960), (-1040, -1200), (-820, -1010) }) b.Thing("LinenCart", V(x, low, z), new(52, 46, 52), x % 90);
            b.Thing("LinenCart", V(-2290, low, -1100), new(52, 46, 32), 90);
            foreach (var x in new[] { -1900, -1450, -1000 })
            {
                b.Hang(V(x, low + lh - 12, -1100));
                // Sheets on a line, to come round the end of.
                var z = x == -1450 ? -1000f : -1180f;
                b.Trim(V(x - 130, low + 150, z + 1), V(x + 130, low + 152, z - 1), Surface.Plates, Surface.Plates);
                for (var k = 0; k < 4; k++) b.Slab(V(x - 98 + 65 * k, low + 96, z), new(58, 108 - 7 * (k % 2), 1.5f), Quaternion.Euler(0, 5 * (k % 3 - 1), 0), Surface.White, Surface.White);
            }
            b.Words("LAUNDRY", V(-1500, low + 190, lf + 2), Vector3.back, 30, Color.white * 0.9f);
            b.Words("WE GET EVERYTHING OUT", V(-1500, low + 160, lf + 2), Vector3.back, 11, Color.white * 0.9f);

            // The cold room, where the ones who got better are.
            const float m0 = -620, m1 = 448, mn = -1050, mf = -1500;
            b.Room(m0, m1, low, 200, mn, mf, Surface.Slabs, Surface.Tiles, Surface.Concrete, new Way('w', -1250, 130, 122), new Way('e', -1250, 120, 118));
            foreach (var x in new[] { -470, -300, -130, 40, 210 }) b.Thing("ColdDrawers", V(x, low, mf + 20), new(156, 92, 40), 180);
            foreach (var x in new[] { -420, -60, 250 })
            {
                b.Thing("TheatreTable", V(x, low, -1200), new(28, 38, 82), 90);
                b.Strip(V(x, low + 200, -1230));
            }
            b.Model("Gurney", V(-250, low, -1090), 90);
            b.Thing("Cabinet", V(-590, low, -1100), new(28, 54, 20), 90);
            b.Words("PLEASE RETURN BODIES\nTO THE DRAWER THEY CAME FROM", V(-100, low + 150, mn - 2), Vector3.forward, 12, Ink);

            // The heart bank.
            const float d0 = 150, d1 = 1150, dn = -1532, df = -2400, dh = 250;
            b.Room(d0, d1, low, dh, dn, df, Surface.Plates, Surface.Tiles, Surface.Concrete, new Way('n', Gate.x, 150, 140));
            foreach (var x in new[] { 270, 400, 840, 970, 1100 })
                foreach (var z in new[] { -1700, -1830, -1960 })
                    if (!(x == 840 && z == -1960)) b.Thing("HeartRack", V(x, low, z), new(104, 88, 20), x < 600 ? 90 : -90);
            for (var k = 0; k < 3; k++) b.Thing("HeartRack", V(330 + 120 * k, low, df + 14), new(104, 88, 20), 180);
            b.Box(V(560, low, -2190), V(740, low + 38, -2240), Surface.Plates, Surface.Plates);
            b.Model("HeartBox", V(650, low + 38, -2214), 180);
            foreach (var (x, z) in new[] { (650, -1640), (650, -1900), (650, -2200), (300, -2150), (1000, -2150), (330, -1640), (980, -1640) }) b.Strip(V(x, low + dh, z));
            b.Words("YOUR HEART IS WITH US", V(650, low + 200, df + 2), Vector3.back, 24, Color.white * 0.9f);
            b.Words("AND WILL BE SENT ON", V(650, low + 172, df + 2), Vector3.back, 11, Color.white * 0.9f);
            b.Thing("Fridge", V(1120, low, -2240), new(28, 62, 30), -90);
            b.Thing("Fridge", V(1120, low, -2280), new(28, 62, 30), -90);
        }

        /// Out at the front, in the sun.
        static void Front(LevelBuilder b)
        {
            const float z0 = -Long - 16, z1 = -2820;
            b.Box(V(-740, -24, z0), V(740, 0, z1 - 20), Surface.Concrete, Surface.Asphalt, false);
            b.Box(V(-260, 0, z0), V(260, 5, z0 - 90), Surface.Concrete, Surface.Paving, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * Half, 0, z0), V(s * (Half + 24), 190, z1), Surface.Brick, Surface.Concrete);
                b.Trim(V(s * (Half - 5), 184, z0), V(s * (Half + 29), 196, z1), Surface.Concrete, Surface.Concrete);
                b.Solid(V(s * Half, 190, z0), V(s * (Half + 24), 1600, z1));
                // Beds of a different kind.
                b.Box(V(s * (Half - 4), 0, -2000), V(s * (Half - 90), 16, -2700), Surface.Brick, Surface.Grass);
                for (var k = 0; k < 4; k++) b.Model("Pine", V(s * (Half - 46), 14, -2080 - 180 * k), 70 * k, 0.32f);
                foreach (var x in new[] { 200, 240 }) b.Trim(V(s * x, 0, z0 - 6), V(s * (x + 8), 236, z0 - 14), Surface.White, Surface.White);
            }
            b.Box(V(-Half, 0, z1), V(-190, 190, z1 - 24), Surface.Brick, Surface.Concrete);
            b.Box(V(190, 0, z1), V(Half, 190, z1 - 24), Surface.Brick, Surface.Concrete);
            b.Solid(V(-Half - 24, 0, z1 - 4), V(Half + 24, 1600, z1 - 24));
            b.Solid(V(-740, High, z0 - 1), V(740, 1600, z0 + 20));
            for (var x = -176; x <= 176; x += 22) b.Trim(V(x - 2, 0, z1 - 8), V(x + 2, 150, z1 - 14), Surface.Plates, Surface.Plates);
            foreach (var y in new[] { 20, 130 }) b.Trim(V(-190, y, z1 - 7), V(190, y + 5, z1 - 15), Surface.Plates, Surface.Plates);
            // The porch they bring you in under.
            b.Box(V(-300, 244, z0), V(300, 262, z0 - 190), Surface.White, Surface.Roof, false);
            b.Words("MORROW GENERAL", V(0, 253, z0 - 191), Vector3.forward, 16, Ink);
            b.Model("Ambulance", V(0, 0, -2470));
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * 34, 0, -2374), V(s * 42, 88, -2570), true);
            b.Solid(V(-42, 0, -2392), V(42, 88, -2570), true);
            foreach (var x in new[] { -400, 400 }) for (var k = 0; k < 4; k++) b.Trim(V(x - 110, 0, -2160 - 130 * k), V(x + 110, 0.7f, -2166 - 130 * k), Surface.White, Surface.White);
            b.Thing("LinenCart", V(-430, 0, -2420), new(52, 46, 40), 20);
            b.Thing("Gurney", V(170, 0, -2280), new(40, 36, 78), 12);
        }

        // ---- only for the beginning ----

        /// What came down on top of you, and the corridor after it. Nobody goes back.
        static void NextDoor(LevelBuilder b)
        {
            float x = Ruin.x;
            var random = new System.Random(12);
            float Some(float low, float high) => Mathf.Lerp(low, high, (float)random.NextDouble());
            b.Box(V(x - 420, -16, 260), V(x + 420, 0, -1200), Surface.Concrete, Surface.Slabs, false);
            foreach (var s in new[] { -1, 1 })
                for (var z = 200; z > -1100; z -= 130) // what's left of the walls, no two of them as high
                {
                    var high = Some(120, 330);
                    b.Trim(V(x + s * (230 + Some(-14, 14)), 0, z), V(x + s * 290, high, z - 132), Surface.Wall, Surface.Brick, true);
                    b.Trim(V(x + s * (226 + Some(-10, 10)), 0, z - 6), V(x + s * 290, high * Some(0.5f, 0.8f), z - 92), Surface.Brick, Surface.Brick);
                }
            for (var i = 0; i < 9; i++)
            {
                var s = i % 2 * 2 - 1;
                b.Model("Rubble", V(x + s * Some(i is > 2 and < 6 ? 165 : 112, 200), 0, 90 - 118 * i), Some(0, 360), Some(0.7f, 1.15f));
                b.Slab(V(x + Some(-170, 170), Some(200, 290), 40 - 130 * i), new(Some(120, 260), 12, Some(70, 150)), Quaternion.Euler(Some(-24, 24), Some(0, 180), Some(-28, 28)), Surface.Concrete, Surface.Planks);
            }
            // Iron, leant where it fell.
            foreach (var (dx, z, lean) in new[] { (168f, -95f, -24f), (-150f, -240f, -38f), (128f, -420f, 52f), (-90f, -560f, -30f) })
            {
                var beam = b.Model("Girder", V(x + dx, 0, z), 0, new Vector3(0.8f, 2.6f, 0.8f));
                beam.transform.rotation = Quaternion.Euler(8, dx, lean) * beam.transform.rotation;
            }
            // And a corner of a wall that's still up, right beside the way, to lean on.
            float side = Admission.Post.x, by = -Admission.Post.z;
            b.Trim(V(side, 0, by + 11), V(side + 15, 104, by - 13), Surface.Brick, Surface.Brick, true);
            b.Trim(V(side + 15, 0, by + 8), V(side + 52, 47, by - 10), Surface.Brick, Surface.Brick, true);
            b.Model("OfficeDesk", V(x - 130, 0, -60), 34);
            b.Model("OfficeChair", V(x - 84, 3, -130), 70).transform.Rotate(84, 0, 0, Space.World);
            b.Model("Cabinet", V(x + 150, 8, -250), 20).transform.Rotate(0, 0, 76, Space.World);
            b.Words("FIRE ASSEMBLY POINT", V(x + 224, 96, -330), Vector3.left, 10, new Color(0.6f, 0.2f, 0.14f));

            // And along to the ward, on your back.
            float cx = Passage.x, cz = -Passage.z;
            Clean(b, cx - 90, cx + 90, 0, 150, cz + 200, cz - 1900, Surface.Lino, Surface.White);
            for (var k = 0; k < 11; k++)
            {
                b.Model("CeilingLamp", V(cx, 150, cz + 60 - 170 * k));
                if (k % 2 == 0) b.Light(V(cx, 128, cz + 60 - 170 * k), 0.9f);
                if (k % 3 == 1) b.Model(k % 2 == 0 ? "PosterHeart" : "PosterMan", V(cx - 88, 50, cz - 170 * k), 90);
                if (k % 3 == 2) b.Model("Gurney", V(cx + 70, 0, cz - 170 * k));
            }
        }
    }
}
