using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Creative Accounting: a floor that doesn't add up. In order:
    ///   the long corridor, which comes out where it went in, until you turn round;
    ///   a corridor that wrings itself out;
    ///   the open plan office, open on all four sides, where down changes every so often;
    ///   the filing drum, which goes round;
    ///   the stairs, which only go to themselves, until you fall far enough;
    ///   an office, and its door, which is bigger on the other side;
    ///   the waiting room, whose doors all lead back into it but one.
    public static partial class Levels
    {
        /// The long corridor; the two that twist; the open plan's middle, half its height, and one copy of it to the next.
        const float LongFrom = -720, LongTo = -2320, WringFrom = -2700, WringTo = -3560, Turn = 320, OpenFrom = -3576, OpenTo = -5076;
        public const float OpenApart = 2600;
        /// The drum, and how far down its bottom is; the stairwell, and how far it is from one time round to the next.
        const float DrumFrom = -5300, DrumTo = -7560, DrumMiddle = 40, DrumRound = 380, WellFrom = -7800, WellTo = -8440, Round = 640, WellLow = -960, WellTop = 960;
        /// The office under it and the same one five times the size; the waiting rooms, one above another that you never see; and the last corridor.
        const float SmallFrom = -8800, SmallTo = -9440, BigFrom = -9700, WaitFrom = -12900, WaitTo = -13460, WaitApart = 1600, LastFrom = -13600, LastTo = -14500;
        const int Bigger = 5;

        static Floor Accounting => new()
        {
            name = "6  CREATIVE ACCOUNTING", words = "SIXTH FLOOR. THIS IS WHERE WE HIDE THE LOSSES. WE LOST AN AUDITOR IN THERE IN MARCH",
            // Up on the desk, once you're small enough for that to be a climb.
            hearts = new[] { V(157 * Bigger, 30 * Bigger, BigFrom - 208 * Bigger) },
            along = 28000, end = LastTo - Thick - Tower.Deep, kind = typeof(Folding), build = BuildAccounting, music = "Foundry",
            staff = new (int, Vector3)[]
            {
                (18, V(30, 0, -1300)), (20, V(-40, 0, -1750)), (19, V(20, 0, -2150)),
                (19, V(-150, 0, -4150)), (18, V(180, 0, -4500)), (18, V(0, 0, -4850)),
                (20, V(OpenApart + 120, 0, -4200)), (19, V(OpenApart - 100, 0, -4700)), (18, V(2 * OpenApart - 150, 0, -4300)), (18, V(2 * OpenApart + 20, 0, -4750)), (20, V(3 * OpenApart + 140, 0, -4100)), (19, V(3 * OpenApart - 160, 0, -4600)),
                (20, V(40, 0, -6250)), (18, V(25, 0, -6700)), (19, V(-150, 0, -7270)), (18, V(150, 0, -7290)),
                (19, V(-260, 480, WellTo + 60)), (20, V(-260, -800, WellTo + 60)), (18, V(260, 320, WellTo + 60)),
                (18, V(-760, 150, BigFrom - 1120)), (19, V(800, 150, BigFrom - 1050)), (20, V(-800, 150, BigFrom - 2200)), (18, V(760, 150, BigFrom - 2130)), (19, V(0, 0, BigFrom - 1500)), (20, V(-300, 0, BigFrom - 2600)), (18, V(300, 0, BigFrom - 2700)),
                (20, V(-150, 0, -13250)), (19, V(150, 0, -13300)), (18, V(-150, WaitApart, -13250)), (18, V(150, WaitApart, -13300)), (19, V(-150, 2 * WaitApart, -13250)), (20, V(150, 2 * WaitApart, -13300)),
            },
            stops = new[] { V(0, 1, WringFrom - 60), V(0, 1, DrumFrom - 60), V(-250, 1, WellFrom - 60), V(0, 1, SmallFrom - 60), V(0, 1, BigFrom - 60), V(0, 1, WaitFrom - 60), V(0, 1, LastFrom - 60) },
            mood = new Mood
            {
                fog = new(0.05f, 0.045f, 0.035f), top = new(0.02f, 0.02f, 0.02f), cloud = new(0.05f, 0.05f, 0.05f), sun = Color.black, sunPower = 0, sunWay = Vector3.down,
                // The same from every side, or you could tell which way was up.
                sky = new(0.3f, 0.29f, 0.26f), ground = new(0.3f, 0.29f, 0.26f), lamp = new(1, 0.86f, 0.62f), lampPower = 3.2f, lampRange = 820, near = 300, far = 4200, hands = new(1, 0.94f, 0.84f), wet = 0,
            },
        };

        static void BuildAccounting(LevelBuilder b)
        {
            var random = new System.Random(6);
            var red = new Color(0.55f, 0.06f, 0.04f);
            var ink = new Color(0.06f, 0.05f, 0.05f);

            // ---- where you come in ----
            b.Room(-260, 260, 0, 180, -Tower.Deep - Thick, -704, Surface.Weave, Surface.Wall, Surface.Ceiling, new Way('n', 0), new Way('f', 0, 200, 150));
            b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick), 0);
            foreach (var z in new[] { -260, -540 }) b.Strip(V(0, 180, z));
            b.Thing("Reception", V(-150, 0, -420), new(60, 46, 320), 90);
            b.Thing("OfficePlant", V(220, 0, -160), new(24, 50, 24));
            b.Thing("Cooler", V(230, 0, -360), new(16, 58, 16), -90);
            b.Words("CREATIVE ACCOUNTING", V(0, 165, -704), Vector3.back, 16, ink);
            b.Words("NOTHING HERE ADDS UP.\nTHAT IS THE SERVICE WE OFFER", V(260, 100, -430), Vector3.left, 9, red, "Body");

            // ---- the long corridor ----
            void Long(float from, float to)
            {
                b.Room(-100, 100, 0, 150, from, to, Surface.Weave, Surface.Wall, Surface.Ceiling, new Way('n', 0, 200, 150), new Way('f', 0, 200, 150));
                foreach (var s in new[] { -1, 1 })
                {
                    b.Trim(V(s * 100, 0, from), V(s * 97.6f, 9, to), Surface.Veneer, Surface.Veneer);
                    b.Trim(V(s * 100, 52, from), V(s * 98, 56, to), Surface.Veneer, Surface.Veneer);
                }
            }
            Long(LongFrom, LongTo);
            for (var i = 0; i < 4; i++)
            {
                var z = LongFrom - 200 - 400 * i;
                b.Strip(V(0, 150, z));
                foreach (var s in new[] { -1, 1 })
                {
                    b.Picture("Door", V(s * 100, 55, z - 100 * s), Vector3.left * s, 58);
                    b.Words(new[] { "STILL", "HERE", "AGAIN", "ACCOUNTS" }[i], V(s * 100, 124, z - 100 * s), Vector3.left * s, 7, ink, "Body");
                }
            }
            b.Thing("Cabinet", V(-85, 0, -1180), new(28, 54, 20), 90);
            b.Thing("OfficePlant", V(80, 0, -1560), new(24, 50, 24));
            b.Thing("Cooler", V(-88, 0, -1980), new(16, 58, 16), 90);
            b.Thing("Copier", V(82, 0, -2060), new(30, 44, 46), -90);
            b.Words("IF LOST, GO BACK\nTHE WAY YOU CAME", V(0, 132, LongTo + 150), Vector3.back, 11, red);
            b.Trim(V(-88, 112, LongTo + 148), V(88, 148, LongTo + 142), Surface.White, Surface.White);
            var longIn = b.Doorway(V(0, 75, LongFrom), Vector3.forward, 200, 150);
            var longOut = b.Doorway(V(0, 75, LongTo), Vector3.back, 200, 150);
            longIn.name = "LongIn";
            longOut.name = "LongOut";

            // ---- two that wring themselves out ----
            void Wring(float from, float to, Surface wall, params Way[] ways)
            {
                b.Room(-100, 100, 0, 150, from, to, Surface.Carpet, wall, Surface.Veneer, ways);
                // In short pieces, or there'd be nothing to bend.
                for (var z = from; z > to; z -= 20)
                {
                    var on = Mathf.RoundToInt((from - z) / 20) % 8 == 0;
                    foreach (var s in new[] { -1, 1 })
                    {
                        b.Trim(V(s * 100.5f, 0, z), V(s * 97, 150, z - 20), on ? Surface.Veneer : wall, wall);
                        if (on) b.Trim(V(s * 97, 0, z), V(s * 90, 150, z - 14), Surface.Veneer, Surface.Veneer);
                    }
                    b.Trim(V(-100, -3, z), V(100, 0.6f, z - 20), Surface.Carpet, Surface.Carpet);
                    b.Trim(V(-100, 149, z), V(100, 153, z - 20), on ? Surface.Veneer : Surface.Ceiling, Surface.Ceiling);
                    if (on) b.Trim(V(-90, 140, z), V(90, 150, z - 14), Surface.Veneer, Surface.Veneer);
                }
                for (var z = from - 210; z > to + 100; z -= 320) b.Light(V(0, 128, z));
            }
            var wringIn = b.Doorway(V(0, 75, WringFrom), Vector3.forward, 200, 150);
            wringIn.name = "WringIn";
            Wring(WringFrom, WringTo, Surface.Wall, new Way('n', 0, 200, 150), new Way('f', 0));
            var wringOut = b.Doorway(V(0, 57, WringTo), Vector3.back, 96, 114);
            wringOut.name = "WringOut";

            // ---- the open plan: four times over, each a quarter turn on from the last ----
            var middle = V(0, Turn, 0);
            for (var i = 0; i < 4; i++)
            {
                b.shift = new Vector3(OpenApart * i, 0, 0);
                b.about = middle;
                for (var side = 0; side < 4; side++)
                {
                    b.turned = Quaternion.AngleAxis(90 * (i + side), Vector3.forward);
                    var floor = new[] { Surface.Weave, Surface.Marble, Surface.Veneer, Surface.Carpet }[side];
                    b.Box(V(-Turn - Thick, -Thick, OpenFrom + Thick), V(Turn, 0, OpenTo - Thick), floor, floor, false);
                    foreach (var z in new[] { -3950, -4700 })
                    {
                        b.Strip(V(-Turn + 8, 150, z), 0);
                    }
                    OpenSide(b, side);
                }
                // The ends: a way in at the foot of the first side, and a way out at the foot of the third.
                foreach (var (z, side, way) in new[] { (OpenFrom, 'n', 0), (OpenTo, 'f', 2) })
                {
                    b.turned = Quaternion.AngleAxis(90 * (i + way), Vector3.forward);
                    b.Wall(side, -Turn, Turn, z, 0, Turn, Surface.Wall, new Way(side, 0));
                    b.turned = Quaternion.AngleAxis(90 * (i + way + 2), Vector3.forward);
                    b.Wall(side, -Turn, Turn, z, 0, Turn, Surface.Wall);
                }
                b.turned = Quaternion.AngleAxis(90 * i, Vector3.forward);
                b.Words("ENTRANCE", V(0, 128, OpenFrom), Vector3.forward, 14, ink);
                if (i > 0) b.Doorway(V(0, 57, OpenFrom), Vector3.forward, 96, 114).name = "OpenIn" + i;
                b.turned = Quaternion.AngleAxis(90 * (i + 2), Vector3.forward);
                b.Words("WAY OUT", V(0, 130, OpenTo), Vector3.back, 18, red);
                b.Doorway(V(0, 57, OpenTo), Vector3.back, 96, 114).name = "OpenOut" + i;
            }
            b.shift = Vector3.zero;
            b.turned = Quaternion.identity;

            // ---- the drum: a bridge through a filing system ----
            b.Room(-100, 100, 0, 150, DrumFrom + 16, DrumFrom - 160, Surface.Marble, Surface.Veneer, Surface.Ceiling, new Way('n', 0), new Way('f', 0, 200, 150));
            b.Doorway(V(0, 57, DrumFrom + 16), Vector3.forward, 96, 114).name = "DrumIn";
            b.Strip(V(0, 150, DrumFrom - 70));
            b.Words("RECORDS.\nPLEASE ROTATE STOCK", V(-100, 100, DrumFrom - 70), Vector3.right, 9, ink, "Body");
            float first = DrumFrom - 176, last = DrumTo + 200;
            foreach (var (from, to, wide) in new (float, float, float)[] { (first, first - 420, 150), (first - 560, first - 980, 150), (first - 1120, first - 1480, 150), (first - 1620, last, 150) })
            {
                b.Box(V(-wide / 2, -14, from), V(wide / 2, 0, to), Surface.Planks, Surface.Weave, false);
                foreach (var s in new[] { -1, 1 }) b.Trim(V(s * wide / 2, 0, from), V(s * (wide / 2 - 4), 4, to), Surface.Plates, Surface.Plates);
                b.Thing("Cabinet", V(-52, 0, (from + to) / 2), new(20, 54, 28), 180);
                b.Thing("Cabinet", V(-30, 0, (from + to) / 2), new(20, 54, 28), 180);
                b.Light(V(0, 170, (from + to) / 2));
            }
            // What you land on if you miss: it's there all the way round, but only the bottom of it's any use.
            const int Sides = 12;
            var apothem = DrumRound;
            for (var k = 0; k < Sides; k++)
            {
                var turn = Quaternion.AngleAxis(360f / Sides * k, Vector3.forward);
                b.Collide(V(0, DrumMiddle, (first + last) / 2) + turn * Vector3.down * (apothem + 8), new(2 * apothem * Mathf.Tan(Mathf.PI / Sides) + 8, 16, first - last), turn);
            }
            // Back up on to the bridge, twice: beside it, or you'd hit your head on it, with a landing to step across from.
            foreach (var (z, s) in new[] { (first - 860, 1), (first - 1360, -1) })
            {
                b.Slope(V(s * 120, DrumMiddle - apothem + 2, z + 560), V(s * 120, 0, z), 90, Surface.Planks);
                b.Box(V(s * 120 - 45, -14, z), V(s * 120 + 45, 0, z - 120), Surface.Planks, Surface.Weave, false);
            }
            // The ends of it.
            foreach (var (z, side) in new[] { (first, 'n'), (last, 'f') })
                foreach (var up in new[] { 0, 1 })
                {
                    if (up == 1) b.Wall(side, -420, 420, z, 150, DrumMiddle + 420 - 150, Surface.Veneer);
                    else
                    {
                        b.Wall(side, -420, 420, z, DrumMiddle - 420, 380, Surface.Veneer);
                        b.Wall(side, -420, -100, z, 0, 150, Surface.Veneer);
                        b.Wall(side, 100, 420, z, 0, 150, Surface.Veneer);
                    }
                }
            // The other end, and a gallery along it for whoever's on duty.
            b.Room(-100, 100, 0, 150, last - 16, DrumTo - 28, Surface.Marble, Surface.Veneer, Surface.Ceiling, new Way('n', 0, 200, 150), new Way('f', 0, 200, 150));
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 75, -14, last + 150), V(s * 230, 0, last), Surface.Planks, Surface.Weave, false);
            }
            b.Strip(V(0, 150, last - 120));

            // ---- the stairs ----
            Well(b, ink, red);

            // ---- a small office, and a big one ----
            b.Room(-320, 320, 0, 340, SmallFrom, SmallTo, Surface.Weave, Surface.Wall, null, new Way('f', 0, 60, 100));
            b.Doorway(V(0, 340, (SmallFrom + SmallTo) / 2), Vector3.down, 640, 640).name = "SmallTop";
            foreach (var x in new[] { -230, 230 })
            {
                b.Thing("OfficeDesk", V(x, 0, SmallFrom - 90), new(72, 32, 36), 180);
                b.Thing("OfficeChair", V(x, 0, SmallFrom - 50), new(20, 24, 20), 180);
                b.Thing("Cabinet", V(x + 60, 0, SmallTo + 20), new(20, 54, 28));
                b.Hang(V(x, 340, (SmallFrom + SmallTo) / 2));
            }
            b.Thing("OfficePlant", V(-290, 0, SmallTo + 40), new(24, 50, 24));
            b.Words("SMALL BUSINESS", V(0, 116, SmallTo), Vector3.back, 14, ink);
            b.Words("KNOW YOUR PLACE", V(320, 120, (SmallFrom + SmallTo) / 2), Vector3.left, 20, red);
            b.Doorway(V(0, 50, SmallTo), Vector3.back, 60, 100).name = "SmallOut";
            Big(b, ink, red);

            // ---- the waiting rooms, and the bit of corridor from the big office to them ----
            const float BigTo = BigFrom - (600 + Thick) * Bigger;
            b.Room(-100, 100, 0, 150, BigTo, WaitFrom + 32, Surface.Carpet, Surface.Veneer, Surface.Ceiling, new Way('n', 0, 200, 150), new Way('f', 0, 200, 150));
            b.Strip(V(0, 150, (BigTo + WaitFrom) / 2));
            for (var i = 0; i < 3; i++) Waiting(b, i, ink, red);

            // ---- and out ----
            b.Doorway(V(0, 60, LastFrom), Vector3.forward, 80, 120).name = "LastIn";
            Wring(LastFrom, LastTo, Surface.Tiles, new Way('n', 0, 80, 120), new Way('f', 0));
            b.Model("LiftFrame", V(0, 0, LastTo), 180);
        }

        /// One side's worth of the open plan, stood on.
        static void OpenSide(LevelBuilder b, int side)
        {
            void Desk(float x, float z, float yaw)
            {
                b.Thing("OfficeDesk", V(x, 0, z), new(72, 32, 36), yaw);
                b.Thing("OfficeChair", V(x, 0, z) + Quaternion.Euler(0, yaw, 0) * Vector3.back * 40, new(20, 24, 20), yaw);
            }
            void Screen(float x, float z, float yaw) => b.Thing("Partition", V(x, 0, z), new(72, 60, 5), yaw);
            switch (side)
            {
                case 0:
                    foreach (var z in new[] { -3950, -4350, -4750 })
                        foreach (var s in new[] { -1, 1 })
                        {
                            Desk(s * 170, z, s * 90);
                            Screen(s * 120, z - 60, 0);
                            Screen(s * 190, z - 60, 0);
                        }
                    b.Thing("Copier", V(0, 0, -4550), new(46, 44, 30));
                    break;
                case 1:
                    foreach (var z in new[] { -3900, -4300, -4900 }) for (var k = 0; k < 4; k++) b.Thing("Cabinet", V(-160 + 21 * k + (z == -4300 ? 240 : 0), 0, z), new(20, 54, 28));
                    b.Thing("BoardTable", V(0, 0, -4600), new(90, 30, 260), 90);
                    break;
                case 2:
                    foreach (var z in new[] { -4000, -4500 }) { Desk(-150, z, 0); Desk(130, z - 180, 180); Screen(-150, z + 60, 0); Screen(130, z - 240, 0); }
                    b.Thing("OfficePlant", V(110, 0, -4960), new(24, 50, 24));
                    b.Thing("OfficePlant", V(-110, 0, -4960), new(24, 50, 24));
                    break;
                default:
                    b.Thing("Reception", V(0, 0, -4100), new(320, 46, 60));
                    foreach (var s in new[] { -1, 1 }) { b.Thing("Bench", V(s * 200, 0, -4500), new(30, 26, 130), -s * 90); b.Thing("Cooler", V(s * 200, 0, -4700), new(16, 58, 16), -s * 90); }
                    Desk(0, -4800, 0);
                    break;
            }
        }

        /// The stairwell: steps round the walls, a hole down the middle, and the same storey over and over.
        static void Well(LevelBuilder b, Color ink, Color red)
        {
            const float Low = WellLow - 200, Top = WellTop + 200, Step = 16;
            const int Steps = 10;
            float x0 = -320, x1 = 320;
            foreach (var (side, from, to, face) in new[] { ('n', -336f, 336f, WellFrom), ('f', -336f, 336f, WellTo), ('w', WellTo, WellFrom, x0), ('e', WellTo, WellFrom, x1) })
            {
                b.Wall(side, from, to, face, Low, -Low, Surface.Tiles);
                b.Wall(side, from, to, face, 0, Top, Surface.Tiles, side == 'n' ? new[] { new Way('n', -250) } : System.Array.Empty<Way>());
            }
            // The way in, off the end of the drum.
            b.Room(-336, 100, 0, 150, DrumTo - 60, WellFrom + 16, Surface.Marble, Surface.Veneer, Surface.Ceiling, new Way('n', 0, 200, 150), new Way('f', -250));
            float mid = (WellFrom + WellTo) / 2;
            for (var turn = Mathf.FloorToInt(Low / Round); turn * Round < Top; turn++)
            {
                var y = turn * Round;
                // Clockwise from the landing by the door: over to the right, along, back, and up.
                var corners = new[] { new Vector2(-260, mid + 260), new Vector2(260, mid + 260), new Vector2(260, mid - 260), new Vector2(-260, mid - 260) };
                for (var k = 0; k < 4; k++)
                {
                    Vector2 a = corners[k], c = corners[(k + 1) % 4], way = (c - a).normalized, across = new(Mathf.Abs(way.y), Mathf.Abs(way.x));
                    var rise = y + 160 * k;
                    if (rise > Low && rise < Top) b.Box(V(a.x - 60, rise - 14, a.y + 60), V(a.x + 60, rise, a.y - 60), Surface.Concrete, Surface.Concrete, false);
                    for (var i = 0; i < Steps; i++)
                    {
                        var at = a + way * (60 + 40 * (i + 0.5f));
                        var high = rise + Step * (i + 1);
                        if (high < Low || high > Top) continue;
                        var half = new Vector2(Mathf.Abs(way.x) * 20 + across.x * 60, Mathf.Abs(way.y) * 20 + across.y * 60);
                        b.Box(V(at.x - half.x, high - 14, at.y + half.y), V(at.x + half.x, high, at.y - half.y), Surface.Concrete, Surface.Concrete, false);
                    }
                }
                if (y < Low || y > Top - 200) continue;
                if (turn != 0) b.Picture("Door", V(-250, y + 55, WellFrom), Vector3.back, 58);
                b.Words("FLOOR 6", V(-140, y + 90, WellFrom), Vector3.back, 16, ink);
                b.Words(turn == 0 ? "THE STAIRS ARE\nOUT OF ORDER.\nPLEASE FALL" : "STILL 6", V(140, y + 100, WellTo), Vector3.forward, 18, red);
                b.Light(V(0, y + 120, WellFrom - 40));
                b.Light(V(0, y + 440, WellTo + 40));
            }
            b.Doorway(V(0, WellLow, mid), Vector3.up, 640, 640).name = "WellDown";
            b.Doorway(V(0, WellTop, mid), Vector3.down, 640, 640).name = "WellUp";
        }

        /// The same sort of office, for somebody five times your size.
        static void Big(LevelBuilder b, Color ink, Color red)
        {
            var o = b.about;
            (b.about, b.times) = (V(0, 0, BigFrom), Bigger);
            float N(float z) => BigFrom + z;
            b.Room(-240, 240, 0, 150, BigFrom, N(-600), Surface.Weave, Surface.Wall, Surface.Ceiling, new Way('n', 0, 60, 100), new Way('f', 0, 96f / Bigger, 114f / Bigger));
            b.Doorway(V(0, 50, BigFrom), Vector3.forward, 60, 100).name = "BigIn";
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var z in new[] { -220, -430 })
                {
                    var yaw = s > 0 ? 0f : 180f;
                    b.Model("OfficeDesk", V(s * 145, 0, N(z)), yaw);
                    b.Collide(V(s * 145, 29, N(z)), new(72, 2, 36), Quaternion.identity);
                    foreach (var t in new[] { -1, 1 }) b.Collide(V(s * 145 + t * 25.5f, 16, N(z)), new(17, 22, 31), Quaternion.identity);
                    var turn = Quaternion.Euler(0, yaw, 0);
                    // What's on it, by where the model has it.
                    b.Collide(V(s * 145, 33, N(z)) + turn * new Vector3(-5, 0, -3), new(16, 6, 14), turn);
                    b.Collide(V(s * 145, 35.5f, N(z)) + turn * new Vector3(-27, 0, 8.5f), new(14, 11, 13), turn);
                    b.Collide(V(s * 145, 32, N(z)) + turn * new Vector3(24, 0, 6), new(10, 4, 10), turn);
                    b.Thing("OfficeChair", V(s * 145, 0, N(z)) + turn * Vector3.back * 34, new(18, 20, 18), yaw);
                    b.Thing("Ledgers", V(s * 98, 0, N(z)), new(12, 6, 9), 20 * s);
                    b.Thing("Ledgers", V(s * 98 - 10 * s, 0, N(z) + 11), new(12, 6, 9), 70);
                    b.Thing("Ledgers", V(s * 100, 6, N(z)), new(12, 6, 9), -10 * s);
                    b.Thing("Ledgers", V(s * 102, 12, N(z)), new(12, 6, 9), 35 * s);
                }
                b.Thing("Partition", V(s * 145, 0, N(-325)), new(72, 60, 5));
                b.Thing("Cabinet", V(s * 220, 0, N(-560)), new(20, 54, 28));
                b.Thing("Cabinet", V(s * 199, 0, N(-560)), new(20, 54, 28));
                b.Strip(V(s * 120, 150, N(-320)));
            }
            b.Thing("OfficePlant", V(-215, 0, N(-40)), new(22, 50, 22));
            b.Thing("Cooler", V(215, 0, N(-60)), new(16, 58, 16), -90);
            // What's been dropped.
            b.Thing("Mug", V(26, 0, N(-150)), new(3.4f, 4, 3.4f), 30);
            b.Thing("Stapler", V(-34, 0, N(-205)), new(1.4f, 2.4f, 6), 60);
            b.Thing("Pencil", V(12, 0, N(-250)), new(0.4f, 0.4f, 6.4f), 100);
            b.Thing("Telephone", V(-20, 0, N(-330)), new(10, 5, 10), 200);
            b.Thing("Ledgers", V(40, 0, N(-390)), new(12, 6, 9), 15);
            b.Thing("Typewriter", V(-30, 0, N(-470)), new(16, 8, 14), 20);
            b.Thing("Stapler", V(28, 0, N(-520)), new(1.4f, 2.4f, 6), -40);
            b.Words("THINK BIG", V(0, 112, N(-600)), Vector3.back, 14, red);
            b.Words("GOOD MORROW", V(240, 100, N(-325)), Vector3.left, 14, ink);
            for (var x = -160; x <= 160; x += 160) for (var z = -100; z >= -540; z -= 220) b.Light(V(x, 110, N(z)));
            (b.about, b.times) = (o, 1);
        }

        /// A room with a door in the wall, six times. It's built three times over, straight up, and they're not quite the same.
        static void Waiting(LevelBuilder b, int copy, Color ink, Color red)
        {
            b.shift = Vector3.up * (WaitApart * copy);
            var ways = new List<Way>();
            if (copy == 0) ways.Add(new Way('n', 0));
            var middle = (WaitFrom + WaitTo) / 2;
            var doors = new (char side, float at)[] { ('w', middle + 130), ('w', middle - 130), ('f', -130), ('f', 130), ('e', middle - 130), ('e', middle + 130) };
            foreach (var (side, at) in doors) ways.Add(new Way(side, at, 80, 120));
            b.Room(-280, 280, 0, 170, WaitFrom, WaitTo, Surface.Carpet, Surface.Veneer, Surface.Ceiling, ways.ToArray());
            for (var k = 0; k < doors.Length; k++)
            {
                var (side, at) = doors[k];
                var (where, out_) = side switch { 'w' => (V(-280, 0, at), Vector3.right), 'e' => (V(280, 0, at), Vector3.left), _ => (V(at, 0, WaitTo), Vector3.back) };
                b.Doorway(where + Vector3.up * 60, out_, 80, 120).name = $"Wait{copy}{k}";
                b.Words("EXIT", where + Vector3.up * 134, out_, 13, red);
            }
            // Furniture, on the floor, and then less so.
            void Set(string name, float x, float z, Vector3 size, float yaw)
            {
                if (copy == 2) (b.about, b.turned) = (V(0, 85, middle), Quaternion.AngleAxis(180, Vector3.forward));
                b.Thing(name, V(x, 0, z), size, yaw);
                (b.about, b.turned) = (Vector3.zero, Quaternion.identity);
            }
            Set("Bench", -60, middle, new(130, 26, 30), 0);
            Set("Bench", 80, middle, new(130, 26, 30), copy == 1 ? 25 : 180);
            Set("OfficePlant", -245, WaitTo + 35, new(24, 50, 24), 0);
            Set("OfficePlant", 245, WaitTo + 35, new(24, 50, 24), 0);
            Set("Cooler", 0, WaitTo + 14, new(16, 58, 16), 0);
            Set("BoardTable", 180, WaitFrom - 60, new(180, 30, 70), 0);
            b.Words(copy switch { 0 => "PLEASE TAKE A SEAT", 1 => "PLEASE TAKE THE SEAT BACK", _ => "PLEASE GET DOWN" }, V(copy == 0 ? -170 : 0, 120, WaitFrom), Vector3.forward, copy == 0 ? 8 : 12, ink);
            if (copy == 0) b.Words("IF YOU CAN SEE YOURSELF,\nYOU'RE GOING NOWHERE", V(170, 120, WaitFrom), Vector3.forward, 8, red);
            b.Strip(V(-120, 170, middle));
            b.Strip(V(120, 170, middle));
            b.shift = Vector3.zero;
        }
    }

    /// What goes on up there.
    public class Folding : Storey
    {
        /// How long down stays down for in the open plan, and how much warning you get.
        const float Settled = 11, Warning = 2.6f;
        /// Falls it takes.
        const int Falls = 3;

        readonly Dictionary<string, Portal> ways = new();
        readonly List<(Transform pivot, float speed)> rings = new();
        readonly List<Echo> echoes = new();
        /// Which copy of the open plan you're in, or -1; and how long until it turns.
        int copy = -1;
        float turning, onStairs;
        int fallen;

        Vector3 Middle(int i) => At(Levels.OpenApart * i, 320, 0);
        Quaternion Between(int from, int to) => Quaternion.AngleAxis(90 * (to - from), Vector3.forward);
        /// Where a place in one copy of the open plan is in another.
        Vector3 Map(Vector3 at, int from, int to) => Middle(to) + Between(from, to) * (at - Middle(from));

        int Copy(Vector3 at)
        {
            var z = at.z - plan.along;
            if (z < 3570 || z > 5080 || at.y < -40 || at.y > 680) return -1;
            var i = Mathf.RoundToInt(at.x / Levels.OpenApart);
            return Mathf.Abs(at.x - i * Levels.OpenApart) < 340 ? i : -1;
        }

        /// Which doorway leads where.
        public void Join()
        {
            foreach (var portal in GetComponentsInChildren<Portal>(true)) ways[portal.name] = portal;
            void Lead(string from, string to) => ways[from].to = ways[to];
            Lead("LongOut", "LongIn");
            Lead("LongIn", "WringIn");
            ways["LongIn"].gameObject.SetActive(false);
            ways["LongOut"].used = () => ways["LongIn"].gameObject.SetActive(true);
            for (var i = 1; i < 4; i++) Lead("OpenIn" + i, "WringOut");
            for (var i = 0; i < 4; i++) Lead("OpenOut" + i, "DrumIn");
            // Back the way you came, or as good as: there's nothing built behind these.
            Lead("WringIn", "LongIn");
            Lead("DrumIn", "OpenOut2");
            Lead("SmallTop", "WellDown");
            Lead("LastIn", "Wait24");
            Lead("WellDown", "WellUp");
            Lead("WellUp", "WellDown");
            ways["WellDown"].used = () => { if (++fallen == Falls) ways["WellDown"].to = ways["SmallTop"]; };
            Lead("SmallOut", "BigIn");
            Lead("BigIn", "SmallOut");
            // In pairs, but for one in each room.
            var right = new[] { 3, 0, 4 };
            for (var i = 0; i < 3; i++)
            {
                var wrong = new List<int> { 0, 1, 2, 3, 4, 5 };
                wrong.Remove(right[i]);
                for (var k = 0; k < wrong.Count; k++) Lead($"Wait{i}{wrong[k]}", $"Wait{i}{wrong[(k + 2) % wrong.Count]}");
                Lead($"Wait{i}{right[i]}", i < 2 ? $"Wait{i + 1}{(right[i] + 3) % 6}" : "LastIn");
                var next = i + 1;
                ways[$"Wait{i}{right[i]}"].used = () => { foreach (var hunter in staff) if (Mathf.FloorToInt((hunter.Feet.y + 100) / 1600) == next) hunter.Rouse(true); };
            }
        }

        public override void Prepare()
        {
            Join();
            var twists = new Vector4[8];
            twists[0] = new(plan.along + 2700, plan.along + 3560, 0.0042f, 400);
            twists[1] = new(plan.along + 13600, plan.along + 14500, -0.0075f, 400);
            Shader.SetGlobalVectorArray("_Twists", twists);
            Shader.SetGlobalFloat("_TwistCount", 2);
            Drum();
            foreach (var hunter in staff)
            {
                var mine = Copy(hunter.Feet);
                if (mine < 0) continue;
                hunter.here = at => Copy(at) is >= 0 and var i ? Map(at, i, mine) : at;
                hunter.there = at => copy < 0 ? at : Map(at, mine, copy);
                echoes.Add(Echo.Of(hunter, mine, this));
            }
        }

        /// Rings of shelving that go round the bridge, each the other way from the one before.
        void Drum()
        {
            const int Sides = 12;
            const float Long = 230, From = 5476, To = 7360, Round = 380;
            for (var i = 0; From + Long * i < To; i++)
            {
                var pivot = new GameObject("Ring").transform;
                pivot.SetParent(transform, false);
                float z = From + Long * (i + 0.5f), long_ = Mathf.Min(Long, To - From - Long * i);
                var b = new LevelBuilder(pivot);
                var wide = 2 * Round * Mathf.Tan(Mathf.PI / Sides);
                for (var k = 0; k < Sides; k++)
                {
                    var turn = Quaternion.AngleAxis(360f / Sides * (k + 0.5f), Vector3.forward);
                    var surface = ((k + i) % 4) switch { 0 => Surface.Veneer, 1 => Surface.Wall, 2 => Surface.Weave, _ => Surface.Wall };
                    b.Slab(turn * Vector3.down * (Round + 6), new(wide + 3, 12, long_ - 6), turn, surface, surface);
                    b.Slab(turn * new Vector3(-wide / 2, -Round + 3, 0), new(7, 12, long_ - 6), turn, Surface.Plates, Surface.Plates);
                    if ((k * 7 + i * 3) % 5 > 1) continue;
                    // Furniture, the way up it was when it was put there.
                    var name = new[] { "Cabinet", "OfficeDesk", "OfficeChair", "Partition", "OfficePlant" }[(k + 2 * i) % 5];
                    b.turned = turn;
                    b.Model(name, Vector3.down * Round, 90 * (k % 4));
                    b.turned = Quaternion.identity;
                }
                b.Finish();
                foreach (var solid in pivot.GetComponentsInChildren<Collider>()) Destroy(solid);
                pivot.position = At(0, 40, 0) + Vector3.forward * z;
                rings.Add((pivot, (i % 2 == 0 ? 1 : -1) * (16 + 5 * (i % 3))));
            }
        }

        /// There's nobody you have to see to: you've only got to find it.
        public override bool Done => Vector3.Distance(You.State.position, At(0, 0, plan.end)) < 700;

        public override void Enter(Vector3 at)
        {
            foreach (var hunter in staff) if (hunter.Feet.y < 1000) hunter.Rouse(false);
            copy = -1;
            fallen = 0;
        }

        void Update()
        {
            foreach (var (pivot, speed) in rings) pivot.Rotate(0, 0, speed * Time.deltaTime);
        }

        public override void Tick(float dt)
        {
            Prompt = null;
            var at = You.State.position;
            var z = at.z - plan.along;
            // The drum pulls at your sense of up; nowhere else does anything of the kind on purpose.
            var drum = z is > 5480 and < 7360 && Mathf.Abs(at.x) < 400;
            You.Sway = Mathf.MoveTowards(You.Sway, drum ? 9 * Mathf.Sin(Time.time * 0.55f) : 0, dt * 14);

            var now = Copy(at);
            if (now != copy)
            {
                if (copy < 0) turning = Settled;
                copy = now;
            }
            if (copy >= 0 && z > 3700) Turn(dt);

            var well = z is > 7800 and < 8440 && at.y > -1300;
            onStairs = well ? onStairs + dt : 0;
            if (well && onStairs > 24 && fallen < Falls) Prompt = "YOU CAN'T WALK OUT OF HERE. THE HOLE IN THE MIDDLE'S FREE";
        }

        /// Down's about to be somewhere else.
        void Turn(float dt)
        {
            var before = turning;
            turning -= dt;
            if (turning < Warning)
            {
                Prompt = "THIS OFFICE IS BEING RESTRUCTURED. HOLD ON TO SOMETHING";
                You.Sway = 7 * (1 - turning / Warning) * Mathf.Sin(Time.time * 9);
                if (before >= Warning) Sfx.Play("Groan", 0.9f);
            }
            if (turning > 0) return;
            turning = Settled;
            var (from, to) = (copy, (copy + 1) % 4);
            // Not into the furniture, nor through what's now the floor.
            You.Through(Between(from, to), p =>
            {
                var there = Map(p, from, to);
                var middle = Middle(to);
                return new(Mathf.Clamp(there.x, middle.x - 296, middle.x + 296), Mathf.Clamp(there.y, middle.y - 250, middle.y + 296), there.z);
            });
            You.Shake(0.7f);
            Sfx.Play("Boom", 0.4f);
            copy = to;
        }

        public override void Leave()
        {
            base.Leave();
            You.Sway = 0;
        }

        /// Somebody in another copy of the open plan, as you see them from yours: on a wall, or the ceiling. Whatever's done to
        /// them there is done to them.
        class Echo : Target
        {
            Hunter of;
            Folding floor;
            int home;
            readonly List<(Transform from, Transform to)> bones = new();
            Transform body;

            public static Echo Of(Hunter hunter, int home, Folding floor)
            {
                var echo = new GameObject("Echo").AddComponent<Echo>();
                echo.transform.SetParent(floor.transform, false);
                (echo.of, echo.home, echo.floor) = (hunter, home, floor);
                echo.body = Instantiate(hunter.Body.gameObject, echo.transform).transform;
                Destroy(echo.body.GetComponent<Actor>());
                var (from, to) = (hunter.Body.GetComponentsInChildren<Transform>(true), echo.body.GetComponentsInChildren<Transform>(true));
                for (var i = 0; i < from.Length && i < to.Length; i++) echo.bones.Add((from[i], to[i]));
                return echo;
            }

            bool Here => floor.copy >= 0 && floor.copy != home && of && !of.Gone;
            public override bool Alive => Here && of.Alive;
            public override Vector3 Feet => Here ? floor.Map(of.Middle, home, floor.copy) - Vector3.up * half.y : Vector3.down * 99999;

            public override void Damage(float amount, Vector3 direction, Wound wound)
            {
                if (!Alive) return;
                Fx.I.Blood(Middle, direction, 14);
                of.Damage(amount, floor.Between(floor.copy, home) * direction, wound);
            }

            void LateUpdate()
            {
                body.gameObject.SetActive(Here && of.Body.gameObject.activeSelf);
                if (!Here) return;
                // On their side, they're as wide as they were tall.
                half = (floor.copy - home) % 2 != 0 ? new(38, 21, 21) : new(21, 38, 21);
                var turn = floor.Between(home, floor.copy);
                body.SetPositionAndRotation(floor.Map(of.Body.transform.position, home, floor.copy), turn * of.Body.transform.rotation);
                body.localScale = of.Body.transform.lossyScale;
                for (var i = 1; i < bones.Count; i++)
                {
                    var (from, to) = bones[i];
                    to.SetLocalPositionAndRotation(from.localPosition, from.localRotation);
                    if (from.gameObject.activeSelf != to.gameObject.activeSelf) to.gameObject.SetActive(from.gameObject.activeSelf);
                }
            }
        }
    }
}
