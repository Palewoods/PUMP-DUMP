using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The City: the landing, the dock, the high street, the theatre and the square, the plaza in front of the tower, the arcade
    /// back from the square to the street, and then the station, the train, and Head Office from underneath. It's built in
    /// parts, because the train never moves and everything else has to: see City.
    public static partial class Levels
    {
        /// Where the high street starts and is shut, the theatre's front, and the way down into the station.
        public const float Street = -2700, Shut = -4950, Front = -6900, Down = -9000;
        /// The middle of the way into the station, the hall's floor, and the platform's.
        public const float Gate = -500, Hall = -208, Metro = -708;
        /// The escalators' foot, the train's back door, and the end of the platform.
        public const float Foot = -11100, Tail = -11500, PlatformEnd = -13300;
        /// The middles of the two tracks and of the tunnel round them, the edge of the platform, and one carriage to the next.
        public const float Track = -150, OtherTrack = 140, Tunnel = -5, Edge = -282, Pitch = 760;
        /// Under Head Office: where its trains stop (or don't), its floor, the top of its steps, and the staff lift.
        public const float Buffers = -17300, OfficeFloor = -208, Landing = -18716, StaffLift = Landing - 244 - Thick - PumpDump.Tower.Deep;
        /// The plaza, off the side of the square: where it starts (x), the middle of it (as drawn), and how far it is to the doors.
        public const float Plaza = 1260, PlazaMiddle = -7960, PlazaDeep = 2084;
        /// A place in the plaza, as you come into it from the square: across, and how far in.
        public static Vector3 Before(float across, float ahead, float y = 0) => new(Plaza + ahead, y, -PlazaMiddle - across);
        /// The arcade's floor, from the street's end of it to the square's, and the middles of the ways in.
        public const float ArcadeFrom = Shut - 200, ArcadeTo = ArcadeFrom - 1200, FromStreet = 165, FromSquare = 350;
        /// The pawnbroker's door, and the middle of the gate at the foot of the station's steps.
        public static readonly Vector3 Pawn = V(330, 0, -3957), StationGate = V(Gate, Hall, Down - 32 * 13 - 68);
        /// The court up the alley: the wall at the end of it, and the hall behind that, with how wide and high its door is.
        public const float CourtEnd = -2700, HallEnd = -4100, HallMiddle = -4800;
        public static readonly Vector2 HallDoor = new(110, 130);

        /// How far along the middle of a carriage is, from the last one; and the cab after the five of them.
        public static float Carriage(int i) => i < 5 ? Tail - 360 - Pitch * i : Tail - Pitch * 5 - 150;
        /// A place in a carriage: across, up, and forwards from its middle.
        public static Vector3 Aboard(int car, float x, float y, float ahead) => V(Track + x, Metro + y, Carriage(car) - ahead);

        static Level City()
        {
            var people = Citizens();
            return new Level
            {
                name = "THE CITY", air = "Wind", toll = "STAFF KILLED", blurb = "Tom Morrow's city, on a wet night. Everything in it is a subsidiary. He's in the tower, and he's seen what you did to his ship.",
                spawn = V(0, 152, 900), exit = V(0, 0, StaffLift), way = null, leave = "YOU'RE UNDERNEATH HIM. TAKE THE STAFF LIFT", done = "HEAD OFFICE WILL SEE YOU NOW", city = true, errand = PumpDump.City.Begin, locks = PumpDump.City.Needs,
                hunters = people.ConvertAll(p => p.at).ToArray(), looks = people.ConvertAll(p => p.look).ToArray(),
                guns = new[] { (WeaponKind.Launcher, V(684, 0, -6110)) },
                secrets = new[] { ("FlareGun", V(280, Hall, -9650)) },
                hearts = new[] { V(1010, 0, -1800), V(860, 580, -4640), V(-1700, 240, -6480) },
                rockets = new[]
                {
                    V(760, 0, -8700), V(-980, Hall, -10120), V(-720, Metro, -12600), Aboard(1, 80, 0, 110), Aboard(4, 60, 0, 200),
                    V(630, 0, -6050), V(620, OfficeFloor, -17860), Before(-1150, 480), Before(1150, 1180),
                },
                stops = new[]
                {
                    V(166, 1, -560), V(166, 1, -1200), V(304, 1, -1900), V(0, 1, -2780), V(-92, 1, -3650), V(-213, 1, -4400), V(-1200, 1, -4880), // by the stage door, once the street's done
                    V(-1004, 1, -5400), V(-1150, 3, -6700), V(-1150, 3, -7150), Before(0, 60, 1), Before(40, 1150, 1),
                    V(FromSquare, 1, -6600), V(150, 1, -5750), V(1090, 1, -5870), V(220, 1, -4000), V(-700, 3, -8000), V(-60, 3, -8280), V(Gate, Hall + 1, -9740), V(-560, Hall + 1, -10150),
                    V(Gate, Metro + 1, -11300),
                    Aboard(0, 0, 1, -300), Aboard(1, 0, 1, -300), Aboard(2, 0, 1, -20), Aboard(3, 0, 166, -200), Aboard(4, 0, 166, -330), Aboard(4, 0, 1, -130),
                    V(30, OfficeFloor + 1, Buffers - 210), V(120, OfficeFloor + 1, -18150), V(80, 1, Landing - 80),
                },
                calls = new[]
                {
                    (-600f, "ATTENTION ALL STAFF. THE GOOD MORROW HAS ARRIVED EARLY, AND INDOORS"),
                    (1300f, "THE DOCK IS CLOSED. ANYBODY STILL ON THE DOCK IS ALSO CLOSED"),
                    (2800f, "GOOD EVENING, SHOPPERS. A DEAD MAN IS ON THE HIGH STREET. DO NOT SERVE HIM"),
                    (5700f, "PLEASE BE UPSTANDING FOR EMPLOYEE OF THE NIGHT"),
                    (7000f, "TOM MORROW HERE. DO MIND THE STATUE. I'M NOT FINISHED"),
                    (9520f, "THERE IS NO TRAIN. THERE HASN'T BEEN A TRAIN SINCE 1959. IT'S DUE IN A MINUTE"),
                    (13600f, "TOM MORROW HERE. THAT LINE GOES ROUND IN A CIRCLE, LESTER. IT DOESN'T GO UNDERNEATH ANYTHING"),
                    (17500f, "HE'S UNDERNEATH? WHAT'S UNDERNEATH? OH. SEND EVERYBODY"),
                },
                mood = new Mood
                {
                    fog = new(0.1f, 0.12f, 0.2f), top = new(0.015f, 0.02f, 0.055f), cloud = new(0.2f, 0.2f, 0.32f), sun = new(0.6f, 0.72f, 1), sunPower = 1.5f, sunWay = V(0.35f, -1, -0.45f),
                    sky = new(0.25f, 0.29f, 0.46f), ground = new(0.13f, 0.11f, 0.13f), lamp = new(1, 0.7f, 0.36f), lampPower = 9, hands = new(0.84f, 0.88f, 1), wet = 1, stars = 0.6f,
                },
                build = BuildCity,
            };
        }

        /// Everybody, and who they are. City wakes those who aren't about yet, going by where they stand.
        static List<(int look, Vector3 at)> Citizens()
        {
            var all = new List<(int, Vector3)>();
            void Some(int look, params Vector3[] at) { foreach (var a in at) all.Add((look, a)); }
            const int butcher = 0, handler = 21, docker = 2, fisherman = 3, knife = 8, clerk = 9, police = 13, riot = 14, inspector = 15, commuterA = 16, commuterB = 17;
            // The landing and the dock.
            Some(docker, V(-420, 0, 150), V(-300, 0, -700), V(-450, 0, -1700));
            Some(handler, V(460, 0, -80), V(100, 0, -1250), V(150, 0, -2100));
            Some(fisherman, V(574, 0, -1140), V(820, 0, -1300), V(500, 0, -1700), V(-150, 0, -1950));
            Some(butcher, V(720, 0, -1560), V(960, 0, -1060));
            Some(police, V(-560, 0, -2470), V(620, 0, -2560));
            // The high street, and over it.
            Some(police, V(-200, 0, -3150), V(200, 0, -3500), V(-480, 0, -3950), V(-100, 0, -4350), V(120, 0, -4750), V(600, 520, -4050), V(520, 640, -4400), V(-700, 0, -4870));
            Some(riot, V(40, 0, -3850), V(-150, 0, -4650));
            Some(commuterA, V(-260, 0, -2950), V(270, 0, -3250), V(-440, 0, -3700), V(260, 0, -4150));
            Some(commuterB, V(250, 0, -2850), V(-270, 0, -3420), V(-440, 0, -4120), V(-250, 0, -4500));
            // The staff awards.
            Some(knife, V(-1400, 0, -5250), V(-900, 0, -5300), V(-1150, 0, -5480), V(-1550, -40, -6250), V(-780, -39, -6264));
            Some(clerk, V(-1300, -64, -6056), V(-1000, -64, -6056), V(-1450, -30, -6350), V(-860, -27, -6368), V(-1150, -80, -5900));
            Some(police, V(-1700, 0, -5550), V(-640, 0, -5500), V(-1150, -12, -6500), V(-1500, 240, -6470), V(-800, 240, -6470), V(-1600, 0, -6800), V(-700, 0, -6800));
            // The square.
            Some(police, V(-1500, 0, -7300), V(200, 0, -7200), V(-900, 0, -7800), V(500, 0, -7900), V(-1500, 0, -8300), V(-100, 0, -8700), V(-900, 0, -8750));
            Some(riot, V(-700, 0, -7300), V(100, 0, -8200), V(-1100, 0, -8500));
            Some(commuterA, V(-300, 0, -7100), V(650, 0, -7500));
            Some(commuterB, V(-1650, 0, -7700), V(300, 0, -8650));
            // The ticket hall.
            Some(inspector, V(-700, Hall, -9700), V(-300, Hall, -9720), V(-900, Hall, -10000));
            Some(police, V(-100, Hall, -10050), V(-600, Hall, -10080));
            Some(commuterA, V(-950, Hall, -9600));
            Some(commuterB, V(-150, Hall, -9500));
            // Down on the platform, a few at a time.
            Some(police, V(-700, Metro, -13150), V(-600, Metro, -12900), V(-350, Metro, -13100));
            Some(inspector, V(-500, Metro, -13000));
            Some(riot, V(-560, Metro, -13180), V(-700, Metro, -12950));
            Some(police, V(-400, Metro, -12950), V(-740, Metro, -13220));
            Some(inspector, V(-450, Metro, -13230), V(-650, Metro, -13230));
            Some(police, V(-380, Metro, -13230), V(-560, Metro, -12800));
            // The train, from the back: commuters, the buffet, the post, the guards.
            Some(commuterA, Aboard(0, 0, 0, -120), Aboard(0, 12, 0, 230), Aboard(1, -10, 0, -200));
            Some(commuterB, Aboard(0, -14, 0, 60), Aboard(1, 10, 0, 60));
            Some(inspector, Aboard(0, 0, 0, 300), Aboard(1, 0, 0, 200), Aboard(1, 14, 0, 310), Aboard(2, 10, 0, -240), Aboard(2, 0, 0, 100));
            Some(police, Aboard(2, 0, 0, 150), Aboard(3, 0, 166, 260), Aboard(4, 20, 0, 5), Aboard(4, -30, 0, 250));
            Some(riot, Aboard(4, 0, 0, 180));
            Some(police, V(OtherTrack - 40, Metro + 166, -13900), V(OtherTrack + 40, Metro + 166, -14150), V(OtherTrack - 30, Metro + 166, -14420), V(OtherTrack + 30, Metro + 166, -14700));
            // Before the doors of the tower.
            Some(police, Before(-500, 284), Before(520, 484), Before(-900, 984), Before(850, 1184), Before(-250, 1634), Before(300, 1634));
            Some(riot, Before(-300, 784), Before(0, 1484));
            Some(knife, Before(-600, 1734), Before(600, 1734));
            // Under it: the hall, the steps, and who's minding the lift.
            Some(police, V(-450, OfficeFloor, -17900), V(450, OfficeFloor, -17800), V(-100, OfficeFloor, -18150), V(560, OfficeFloor, -18230), V(-580, OfficeFloor, -18200), V(-400, 0, Landing - 120), V(420, 0, Landing - 120));
            Some(riot, V(200, OfficeFloor, -18050), V(-360, OfficeFloor, -18230), V(0, 0, Landing - 90));
            Some(inspector, V(-150, OfficeFloor, -17760), V(330, OfficeFloor, -17640));
            Some(knife, V(-560, OfficeFloor, -18070), V(560, OfficeFloor, -18070), V(-150, 0, Landing - 190));
            // Not about until the city's shut; then on duty, in the arcade, its police station, the street and the theatre. The
            // first few come straight for you. See City.Late.
            Some(riot, V(300, 0, -6980));
            Some(police, V(400, 0, -6980), V(350, 0, -6720), V(-900, 0, -7500));
            Some(police, V(0, 0, -6200), V(400, 0, -5350), V(700, 0, -5550), V(980, 0, -5600), V(900, 0, -5880));
            Some(inspector, V(150, 0, -5900), V(-40, 0, -5260));
            Some(riot, V(250, 0, -5480), V(690, 0, -5900));
            Some(commuterA, V(20, 0, -5700), V(420, 0, -6100));
            Some(commuterB, V(420, 0, -5820));
            Some(police, V(-100, 0, -4600), V(160, 0, -3800), V(-480, 0, -4050), V(-150, 0, -3300));
            Some(handler, V(-200, 0, -4200), V(180, 0, -3350));
            Some(clerk, V(-1150, 0, -5480), V(-1300, -64, -6056));
            Some(knife, V(-900, 0, -5350));
            return all;
        }

        /// How many of them those last are.
        public const int OnDuty = 25;

        static void BuildCity(LevelBuilder b)
        {
            BuildTown(b.Part("Town"));
            BuildArcade(b.Part("Arcade"));
            var plaza = b.Part("Plaza");
            (plaza.turned, plaza.shift) = (Quaternion.Euler(0, 90, 0), Before(0, 0));
            BuildPlaza(plaza);
            BuildStation(b.Part("Station"));
            BuildTrain(b.Part("Train"));
            var rival = b.Part("Rival");
            foreach (var z in new[] { -13760, -14520 })
            {
                rival.Model("CarClosed", V(OtherTrack, Metro, z));
                rival.Solid(V(OtherTrack - 130, Metro - 30, z + 380), V(OtherTrack + 130, Metro + 165, z - 380), true);
            }
            BuildOffice(b.Part("Office"));
        }

        static readonly string[] Terraces = { "TerraceA", "TerraceB", "TerraceC" }, Shops = { "ShopMeats", "ShopGowns", "ShopBread", "ShopUrns" };

        /// Three hundred of a street: a shop, flats over it, and a roof to stand on. `at`: the foot of its face; `yaw`: the way that
        /// looks. `set`: how far back the shop is under it, behind an arcade. `open`: a shop front there's a way in through; what's
        /// behind it is up to you.
        static void Lot(LevelBuilder b, Vector3 at, float yaw, int which, float high, float deep = 600, float set = 0, string open = null)
        {
            const float Sill = 140, Storeys = 480, Parapet = 20;
            var turn = Quaternion.Euler(0, yaw, 0);
            Vector3 On(float across, float y, float back) => at + turn * new Vector3(across, y, -back);
            var tall = (high - Sill) / Storeys;
            b.Model(Terraces[which % 3], On(0, Sill - Sill * tall, 0), yaw, new Vector3(1, tall, 1));
            b.Model(open ?? Shops[which % 5 is var k && k < 4 ? k : (which + 1) / 5 % 2], On(0, 0, set), yaw); // there's only the one pawnbroker
            b.Box(On(-150, Sill, 0), On(150, high - Parapet, deep), Surface.Brick, Surface.Roof, false);
            if (open == null)
            {
                b.Box(On(-150, 0, set), On(150, Sill, deep), Surface.Brick, Surface.Brick, false);
                b.Solid(On(-150, 0, set - 18), On(150, Sill, set));
            }
            b.Box(On(-150, high - Parapet, 0), On(150, high, 12), Surface.Brick, Surface.Concrete, false);
            b.Solid(On(-150, high - Parapet, deep - 10), On(150, 3000, deep)); // nothing's built behind it
            if (set == 0) return;
            foreach (var x in new[] { -150, 0 }) b.Box(On(x - 14, 0, 4), On(x + 14, Sill, 32), Surface.Slabs);
        }

        static void StreetLamp(LevelBuilder b, float x, float z, float y = 0)
        {
            b.Model("StreetLamp", V(x, y, z));
            b.Solid(V(x - 8, y, z + 8), V(x + 8, y + 240, z - 8), true);
            b.Light(V(x, y + 176, z));
        }

        /// Half as wide as the ship is, this far (`ahead`) along what's left of her: as in blender/city.py.
        static float Hulk(float ahead) => 260 * Mathf.Pow(Mathf.Cos(Mathf.PI / 2 * Mathf.Clamp01((ahead + 100) / 520)), 0.8f);

        static void BuildTown(LevelBuilder b)
        {
            const float quay = -700, back = 1100;
            const int side = 330;

            b.Ground(V(quay, -60, back), V(1250, 0, Street), Surface.Concrete, Surface.Concrete);
            b.Ground(V(CourtEnd, -140, Street), V(1250, 0, Down), Surface.Concrete, Surface.Asphalt, (V(-1860, -100, -5750), V(-440, 0, -6600)));
            b.Sea(V(-6000, -54, 4500), V(6000, -54, Street + 40), 0.12f, 0, Vector4.zero);

            // ---- the landing: she came in through the wall ----
            const float ship = 600;
            b.Model("Prow", V(0, 0, ship));
            b.Trim(V(-250, -60, ship + 480), V(250, 150, 2600), Surface.Hull, Surface.Deck);
            for (var ahead = -500f; ahead < 418; ahead += 34)
            {
                float mid = ahead + 17, wide = Hulk(mid), z = ship - mid;
                b.Solid(V(-wide, 0, z + 17), V(wide, 150, z - 17), true);
                foreach (var s in new[] { -1, 1 })
                {
                    if (s > 0 && mid is > -10 and < 195) continue; // where the rail's gone
                    b.Solid(V(s * wide, 150, z + 17), V(s * Mathf.Max(wide - 12, 0), 190, z - 17), true);
                }
            }
            b.Solid(V(-300, 150, back + 20), V(300, 1200, back)); // no way back aboard
            b.Slope(V(520, 0, 470), V(230, 150, 500), 70, Surface.Planks);
            b.Crate(330, 0, 590, 64);
            b.Crate(300, 0, 660, 80);
            // The shed: brick, with a hole in it the shape of a mistake.
            b.Ground(V(-700, 0, back + 40), V(700, 420, back), Surface.Brick, Surface.Concrete, (V(-300, 0, back + 40), V(300, 370, back)));
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 700, 0, back), V(s * 740, 420, -300), Surface.Brick, Surface.Concrete);
                foreach (var z in new[] { 900, 300, -150 }) b.Pillar(s * 420, 0, z, 420);
                b.Trim(V(s * 412, 396, back), V(s * 428, 420, -300), Surface.Plates, Surface.Plates);
            }
            b.Ground(V(-740, 0, -300), V(740, 420, -340), Surface.Brick, Surface.Concrete, (V(-200, 0, -300), V(200, 240, -340)));
            foreach (var (x0, x1, z0, z1) in new[] { (-740, 740, 300, -340), (-740, -300, 1140, 300), (300, 740, 1140, 300) }) b.Box(V(x0, 420, z0), V(x1, 440, z1), Surface.Corrugated, Surface.Roof, false);
            foreach (var (x, z, yaw) in new[] { (-170, 120, 10), (170, 90, -25), (-330, 420, 60), (60, 60, 170) })
            {
                b.Model("Rubble", V(x, 0, z), yaw, 0.8f);
                b.Solid(V(x - 45, 0, z + 34), V(x + 45, 20, z - 34));
            }
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * 730, 440, 1140), V(s * 740, 3000, s < 0 ? -340 : -300));
            b.Solid(V(-740, 440, 1130), V(740, 3000, 1140));
            b.Containers(-590, 560, 2, 1);
            b.Containers(590, -40, 1, 3);
            foreach (var (x, z, yaw) in new[] { (-560, 60, 20), (-500, -190, 95), (600, 760, 180) }) b.Thing("Cargo", V(x, 0, z), new(60, 80, 48), yaw);
            b.Hang(V(0, 404, -60));
            b.Hang(V(480, 404, 520));
            b.Hang(V(-520, 404, 300));

            // ---- the dock ----
            b.Solid(V(quay, 0, -300), V(quay - 20, 2400, Street));
            b.Trim(V(quay, 0, -340), V(quay + 26, 12, Street), Surface.Concrete, Surface.Concrete);
            foreach (var z in new[] { -560, -1120, -1680, -2200 }) b.Thing("Bitts", V(quay + 60, 0, z), new(76, 40, 30), 90);
            b.Box(V(1100, 0, -300), V(1240, 620, Street), Surface.Brick, Surface.Roof);
            b.Box(V(740, 0, -300), V(1100, 520, -340), Surface.Brick, Surface.Roof);
            b.Solid(V(740, 520, -300), V(1240, 3000, -310));
            b.Solid(V(1230, 620, -300), V(1240, 3000, Street));
            b.Windows(V(1100, 0, -340), V(1100, 0, -880), Vector3.left, 220, 560, 4);
            b.Windows(V(1100, 0, -1920), V(1100, 0, -2340), Vector3.left, 220, 560, 9);
            foreach (var z in new[] { -720, -2130 }) // cranes over it, for the ship that isn't coming
            {
                b.Model("Crane", V(200, 0, z));
                b.Solid(V(-660, 640, z + 60), V(1060, 720, z - 60), true);
                b.Solid(V(464, 140, z + 66), V(596, 380, z - 66));
                foreach (var s in new[] { -1, 1 })
                    foreach (var k in new[] { 118, -118 }) b.Solid(V(200 + s * 850, 0, z + k + 26), V(200 + s * 790, 620, z + k - 26), true);
            }
            b.Containers(-420, -960, 2, 0);
            b.Containers(-300, -960, 1, 2);
            b.Containers(-120, -1500, 2, 3, true);
            b.Containers(-470, -2050, 1, 1);
            b.Containers(560, -2160, 2, 2);
            b.Carriage(60, -640);
            foreach (var (x, z) in new[] { (-560, -1330), (-600, -1290), (160, -1750) }) b.Thing("Barrel", V(x, 0, z), new(30, 46, 30), x);
            StreetLamp(b, -560, -540);
            StreetLamp(b, -560, -1480);
            StreetLamp(b, 180, -2260);
            StreetLamp(b, 180, -1000);

            // The fish market: a roof on legs, and what's left of the catch.
            const float m0 = -900, m1 = -1900;
            b.Box(V(230, 250, m0 + 20), V(1100, 268, m1 - 20), Surface.Corrugated, Surface.Roof, false);
            b.Trim(V(224, 232, m0 + 26), V(236, 272, m1 - 26), Surface.Plates, Surface.Plates);
            for (var z = m0; z >= m1; z -= 250) b.Pillar(250, 0, z, 250);
            b.Trim(V(250, 0, m0), V(1100, 1, m1), Surface.Tiles, Surface.Tiles);
            foreach (var z in new[] { -1040, -1330, -1620 })
                foreach (var x in new[] { 450, 700 }) b.Thing("FishStall", V(x, 0, z), new(170, 60, 74), x == 450 ? 180 : 0);
            b.Thing("FishStall", V(1050, 0, -1200), new(170, 60, 74), -90);
            foreach (var (x, z) in new[] { (580, -970), (580, -1480), (960, -1500) }) b.Hang(V(x, 236, z));
            // The cold store. The door's behind the last stall.
            b.Ground(V(880, 0, -1650), V(1100, 250, -1666), Surface.Cabin, Surface.Cabin);
            b.Ground(V(880, 0, -1650), V(896, 250, m1), Surface.Cabin, Surface.Cabin, (V(880, 0, -1810), V(896, 116, -1880)));
            b.Box(V(880, 0, m1), V(1100, 250, m1 - 16), Surface.Cabin);
            foreach (var z in new[] { -1690, -1730 }) b.Model("Cargo", V(960, 0, z), z);
            b.Light(V(990, 200, -1780));

            // Customs. Everybody has something.
            const float c0 = -2350;
            foreach (var (z, x0, x1) in new[] { (c0, -330, -130), (Street + 30, -160, 160) })
                b.Ground(V(quay, 0, z), V(1100, 300, z - 30), Surface.Brick, Surface.Concrete, (V(x0, 0, z), V(x1, 150, z - 30)), (V(x0 + 700, 0, z), V(x1 + 700, z == c0 ? 150 : 0, z - 30)));
            b.Box(V(quay, 0, c0), V(quay + 30, 300, Street), Surface.Brick);
            b.Box(V(quay, 300, c0 + 14), V(1100, 320, Street), Surface.Concrete, Surface.Roof, false);
            b.Trim(V(quay, 0, c0), V(1100, 1, Street), Surface.Tiles, Surface.Tiles);
            foreach (var x in new[] { -400, 0, 400 })
            {
                b.Thing("Customs", V(x, 0, -2530), new(200, 46, 52), 180);
                b.Hang(V(x, 286, -2460));
            }
            foreach (var x in new[] { -200, 200 }) b.Thing("Barrier", V(x, 0, -2530), new(130, 42, 20));
            foreach (var (x, z) in new[] { (800, -2480), (860, -2560), (-600, -2620) }) b.Thing("Cargo", V(x, 0, z), new(60, 80, 48), x);

            // ---- the high street ----
            foreach (var s in new[] { -1, 1 }) b.Trim(V(s * side, 0, Street), V(s * 226, 5, Shut), Surface.Concrete, Surface.Paving);
            var heights = new[] { (560, 620), (620, 440), (500, 520), (460, 600), (460, 540), (580, 660), (520, 600) };
            for (var k = 0; k < 7; k++)
            {
                var z = Street - 150 - 300 * k;
                Lot(b, V(-side, 0, z), 90, k * 2 + 1, heights[k].Item1, set: k is >= 3 and <= 4 ? 240 : 0);
                Lot(b, V(side, 0, z), -90, k * 3 + 2, heights[k].Item2, open: k == 4 ? "ShopPawnOpen" : null);
            }
            BuildPawn(b);
            // What the arcade's ends come out against.
            foreach (var z in new[] { -3600, -4200 }) b.Trim(V(-side, 0, z + 3), V(-side - 240, 140, z - 3), Surface.Brick, Surface.Brick);
            // The way up: a dumpster, two landings, and a roof. From there it goes all the way along.
            b.Model("Dumpster", V(284, 0, -3080), 180);
            b.Solid(V(330, 0, -3000), V(240, 80, -3160));
            b.Box(V(330, 140, -3140), V(230, 160, -3250), Surface.Plates, Surface.Grating, false);
            b.Box(V(330, 280, -3020), V(230, 300, -3150), Surface.Plates, Surface.Grating, false);
            foreach (var (name, x, y, z, size) in new[]
            {
                ("Vent", 640, 420, -3180, new Vector3(96, 60, 74)), ("Aerial", 480, 500, -3560, new Vector3(20, 130, 20)), ("WaterTower", 740, 580, -3750, new Vector3(110, 220, 110)),
                ("Vent", 500, 520, -3960, new Vector3(96, 60, 74)), ("Aerial", 800, 640, -4300, new Vector3(20, 130, 20)), ("Vent", 460, 580, -4700, new Vector3(96, 60, 74)),
                ("Vent", -640, 540, -2850, new Vector3(96, 60, 74)), ("WaterTower", -700, 440, -3700, new Vector3(110, 220, 110)),
            }) b.Thing(name, V(x, y, z), size);
            b.Box(V(700, 580, -4560), V(716, 700, -4800), Surface.Brick); // and somebody's washing-up behind here
            // Shut. There's a show on.
            b.Ground(V(-400, 0, Shut), V(1250, 620, ArcadeFrom), Surface.Brick, Surface.Roof, (V(FromStreet - 125, 0, Shut), V(FromStreet + 125, 200, ArcadeFrom))); // right up against the theatre
            Lot(b, V(-165, 0, Shut), 180, 1, 600, 150);
            Mouth(b, FromStreet, Shut, -1);
            Bill(b, V(-165, 70, Shut + 20), 180);
            Bill(b, V(FromStreet + 138, 70, Shut + 13), 180);
            b.Box(V(side, 0, -4800), V(930, 760, Shut), Surface.Brick, Surface.Roof);
            foreach (var (x, yaw) in new[] { (-120, 6), (40, -4), (200, 9) }) b.Thing("Barrier", V(x, 0, -4860), new(130, 42, 20), yaw);
            for (var k = 0; k < 5; k++) StreetLamp(b, k % 2 == 0 ? -245 : 245, -2900 - 450 * k);
            b.Thing("PhoneBox", V(262, 0, -3420), new(54, 118, 54), -90);
            b.Thing("PhoneBox", V(-262, 0, -4420), new(54, 118, 54), 90);
            b.Car(-90, -3300, 0);
            b.Car(130, -3980, 3);
            b.Thing("PoliceVan", V(-40, 0, -4540), new(80, 88, 196), 80);
            b.Light(V(-450, 126, -3900));

            // Nobody lives over here.
            b.Solid(V(-930, 0, Street), V(CourtEnd, 3000, -4200));
            b.Solid(V(-940, 0, Street + 10), V(quay, 3000, Street));
            b.Solid(V(930, 0, Street), V(1250, 3000, Shut));
            b.Solid(V(-1910, 640, Shut), V(1250, 3000, Front));
            b.Solid(V(quay, 330, c0), V(1240, 3000, c0 - 20));

            // ---- the alley, and the court at the end of it ----
            b.Box(V(-930, 0, -4500), V(-2100, 460, -4800), Surface.Brick, Surface.Roof);
            b.Solid(V(-930, 460, -4200), V(-2100, 3000, -4800));
            b.Solid(V(-330, 640, -4800), V(-2100, 3000, Shut));
            b.Windows(V(-930, 0, -4800), V(-2100, 0, -4800), Vector3.forward, 220, 420, 5);
            b.Box(V(-2100, 0, -4000), V(CourtEnd, 560, -4500), Surface.Brick, Surface.Roof);
            b.Box(V(-1900, 0, -5100), V(CourtEnd, 560, -5500), Surface.Brick, Surface.Roof);
            b.Solid(V(-2100, 560, -4480), V(CourtEnd, 3000, -4500));
            b.Solid(V(-1900, 560, -5100), V(CourtEnd, 3000, -5120));
            b.Hang(V(-1200, 176, -4936));
            b.Hang(V(-600, 200, -4812));
            b.Thing("Dumpster", V(-1700, 0, -4848), new(90, 80, 160), -90);
            b.Thing("Barrel", V(-1420, 0, -4920), new(30, 46, 30));
            b.Crate(-2160, 0, -5050, 64);
            b.Light(V(-2250, 200, -4950));
            BuildService(b);

            BuildTheatre(b);
            BuildSquare(b);
            BuildHall(b);
        }

        /// Something to read, pasted to a wall. The words are in Sealed.
        static void Bill(LevelBuilder b, Vector3 at, float yaw)
        {
            var off = Quaternion.Euler(0, yaw + 180, 0) * Vector3.back;
            b.Model("Bill", at, yaw);
            b.Words("NOTICE", at + Vector3.up * 11 + off * 1.3f, off, 7, new Color(0.45f, 0.04f, 0.03f));
        }

        /// One end of the arcade: stone round the way in, its name over it, and windows over that. `s`: which way it looks.
        static void Mouth(LevelBuilder b, float x, float z, int s)
        {
            Vector3 At(float across, float y, float proud) => V(x + across, y, z - s * proud);
            foreach (var e in new[] { -1, 1 })
            {
                b.Box(At(e * 125, 0, 0), At(e * 150, 200, 12), Surface.Slabs, Surface.Slabs);
                b.Trim(At(e * 121, 0, 0), At(e * 150, 22, 16), Surface.Marble, Surface.Marble);
            }
            b.Trim(At(-150, 200, 0), At(150, 262, 14), Surface.Slabs, Surface.Slabs);
            b.Trim(At(-150, 262, 0), At(150, 272, 24), Surface.Marble, Surface.Marble);
            b.Words("MORROW ARCADE", At(0, 238, 14), Vector3.forward * s, 24, new Color(0.8f, 0.6f, 0.28f));
            b.Words("EVERYTHING MUST GO. SO MUST YOU", At(0, 214, 14), Vector3.forward * s, 9, new Color(0.7f, 0.62f, 0.45f));
            b.Windows(At(-150, 0, 0), At(150, 0, 0), Vector3.forward * s, 360, 560, 7);
            b.Light(At(0, 170, 50));
        }

        /// The pawnbroker's, on the right of the street. He takes arms and legs, and keeps them.
        static void BuildPawn(LevelBuilder b)
        {
            const float near = -3916, far = -4184, left = 346, right = 640;
            b.Solid(V(312, 0, -3999), V(330, 140, -4200));
            b.Solid(V(312, 0, -3900), V(330, 140, -3915));
            b.Solid(V(312, 110, -3915), V(330, 140, -3999));
            b.Room(left, right, 0, 124, near, far, Surface.Planks, Surface.Veneer, Surface.Ceiling, new Way('w', Pawn.z * -1, 84, 108));
            b.Box(V(528, 0, near), V(556, 42, far + 70), Surface.Veneer, Surface.Planks);
            b.Thing("Shelf", V(612, 0, -4050), new(240, 84, 38), 90);
            foreach (var (x, z, yaw) in new[] { (380, far + 24, 10), (416, far + 22, -14), (492, near - 26, 30) }) b.Thing("Parcel", V(x, 0, z), new(24, 18, 18), yaw);
            b.Model("Jars", V(542, 42, -3990), -90);
            b.Model("WallClock", V(470, 88, far), 180, 0.5f);
            Bill(b, V(310, 66, -4012), -90);
            b.Thing("Ledgers", V(542, 42, -4080), new(12, 6, 9), 75);
            b.Words("UNREDEEMED", V(390, 96, far), Vector3.back, 12, new Color(0.8f, 0.6f, 0.28f));
            b.Words("WATCHES  TEETH  HANDS  WIVES", V(right, 106, -4050), Vector3.left, 10, new Color(0.8f, 0.6f, 0.28f));
            b.Light(V(440, 104, -4060));
            b.Light(V(590, 108, -3960), 0.6f);
        }

        /// The way back: glass over it, shops down both sides, and the company police in the middle of the right-hand one.
        static void BuildArcade(LevelBuilder b)
        {
            const float left = -100, right = 500, middle = 200, spring = 462, end = ArcadeTo - 40;
            b.Trim(V(left, 0, ArcadeFrom), V(right, 1.5f, ArcadeTo), Surface.Marble, Surface.Marble);
            b.Trim(V(FromStreet - 125, 0, Shut), V(FromStreet + 125, 1.5f, ArcadeFrom), Surface.Tiles, Surface.Tiles);
            for (var k = 0; k < 4; k++)
            {
                var z = ArcadeFrom - 150 - 300 * k;
                Lot(b, V(left, 0, z), 90, k * 2 + 1, 460, 40);
                Lot(b, V(right, 0, z), -90, k * 3 + 1, 460, 60, open: k == 1 ? "PoliceFront" : null);
                b.Model("ArcadeRoof", V(middle, spring, z));
            }
            b.Solid(V(left - 40, spring, ArcadeFrom), V(right + 60, spring + 18, end));
            // The far end of it, and on out to the square.
            (Vector3, Vector3) way = (V(FromSquare - 125, 0, ArcadeTo), V(FromSquare + 125, 200, end));
            b.Ground(V(left - 40, 0, ArcadeTo), V(right + 60, 640, end), Surface.Brick, Surface.Roof, way);
            b.Trim(V(FromSquare - 125, 0, ArcadeTo), V(FromSquare + 125, 1.5f, Front), Surface.Tiles, Surface.Tiles);
            b.Words("WAY OUT", V(FromSquare, 224, ArcadeTo), Vector3.back, 20, new Color(0.8f, 0.6f, 0.28f));
            b.Words("YOU CAN'T TAKE IT WITH YOU. WE CAN", V(FromStreet, 224, ArcadeFrom), Vector3.forward, 14, new Color(0.8f, 0.6f, 0.28f));
            b.Model("ArcadeClock", V(middle, spring + 110, -5750));
            b.Light(V(middle, 300, -5690));
            foreach (var z in new[] { -5230, -6270 }) b.Light(V(middle, 230, z));
            foreach (var (x, z, yaw) in new[] { (middle - 90, -5450, 90), (middle + 90, -5990, -90), (middle - 90, -6200, 90) }) b.Thing("Bench", V(x, 0, z), new(130, 34, 40), yaw);
            foreach (var (x, z) in new[] { (middle, -5450), (middle, -5990), (-60, -5170), (460, -6330) }) b.Thing("OfficePlant", V(x, 0, z), new(24, 50, 24));
            b.Thing("PhoneBox", V(-60, 0, -5600), new(54, 118, 54), 90);
            foreach (var z in new[] { -5300, -5900 }) b.Model("Banner", V(middle, spring - 20, z), 0, 0.7f);
            foreach (var z in new[] { -5150, -6350 }) b.Solid(V(left - 40, 460, z), V(right + 60, 640, z + (z < -6000 ? 10 : -10)));

            // ---- the police station ----
            const float a0 = -5440, a1 = -5760, c0 = -5792, c1 = -6190, x0 = 592, x1 = 1150, high = 170;
            var ink = new Color(0.05f, 0.05f, 0.08f);
            b.Solid(V(right - 17, 0, -5450), V(right, 140, -5555));
            b.Solid(V(right - 17, 0, -5645), V(right, 140, -5750));
            b.Ground(V(right, 0, -5450), V(x0 - Thick, 140, -5750), Surface.Brick, Surface.Brick, (V(right, 0, -5555), V(x0 - Thick, 112, -5645)));
            b.Room(x0, x1, 0, high, a0, a1, Surface.Tiles, Surface.Tiles, Surface.Ceiling, new Way('w', -5600, 90, 112), new Way('f', 1090));
            b.Room(x0, x1, 0, high, c0, c1, Surface.Concrete, Surface.Cabin, Surface.Ceiling, new Way('n', 1090));
            b.Box(V(790, 0, -5570), V(822, 44, a1), Surface.Veneer, Surface.Planks);
            b.Model("Telephone", V(806, 44, -5610), -90);
            b.Thing("Ledgers", V(806, 44, -5680), new(12, 6, 9), 100);
            b.Thing("OfficeChair", V(860, 0, -5660), new(20, 24, 20), -90);
            b.Thing("Bench", V(680, 0, a0 - 24), new(130, 34, 40));
            b.Model("WallClock", V(x1, 120, -5600), -90, 0.6f);
            b.Model("PosterMan", V(900, 40, a0), 0);
            b.Model("PosterHeart", V(1030, 40, a0), 0);
            b.Words("LOST PROPERTY. LOST PERSONS. LOST TEMPERS", V(700, 138, a1), Vector3.back, 8, ink);
            b.Words("CELLS", V(1090, 138, a1), Vector3.back, 16, ink);
            foreach (var x in new[] { 700, 980 }) b.Strip(V(x, high, -5600));
            foreach (var x in new[] { 690, 1000 }) b.Strip(V(x, high, -5890), 90);
            // Three cells, and what they keep behind a wall with a way in it and no door, since nobody would.
            const float bars = -5990;
            foreach (var x in new[] { 842, 964, 1086 })
            {
                b.Model("CellBars", V(x, 0, bars), 180);
                b.Model("Bench", V(x, 0, c1 + 26), 180, 0.8f);
                if (x > 842) b.Box(V(x - 64, 0, bars), V(x - 58, high, c1), Surface.Cabin, Surface.Cabin);
            }
            b.Solid(V(781, 0, bars + 5), V(x1, high, bars - 5), true);
            b.Family(V(964, 0, -6090), 170, 1);
            b.Words("IIII IIII IIII II\nTHEY LET ME KEEP THE PENCIL", V(1086, 110, c1), Vector3.back, 7, ink);
            b.Light(V(964, 130, -6100), 0.5f);
            b.Box(V(776, 0, bars), V(784, high, c1), Surface.Cabin, Surface.Cabin);
            b.Ground(V(x0, 0, bars + 5), V(776, high, bars - 5), Surface.Plates, Surface.Plates, (V(634, 0, bars + 5), V(734, 120, bars - 5)));
            b.Words("ROCKETS", V(684, 144, bars + 5), Vector3.back, 14, new Color(0.75f, 0.68f, 0.55f));
            b.Words("FOR CROWDS", V(684, 128, bars + 5), Vector3.back, 7, new Color(0.75f, 0.68f, 0.55f));
            foreach (var y in new[] { 40, 84 }) b.Box(V(x0, y, c1 + 30), V(776, y + 4, c1), Surface.Planks, Surface.Planks, false);
            for (var k = 0; k < 4; k++) b.Crate(616 + 42 * k, k % 2 == 0 ? 44 : 88, c1 + 15, 24);
            b.Light(V(684, 120, -6090));
        }

        /// Through the door at the end of the court: where you wait to be served, for good. See Customer.
        static void BuildService(LevelBuilder b)
        {
            const float near = HallMiddle + 400, far = HallMiddle - 400, high = 460, deep = 184;
            b.Room(HallEnd, CourtEnd - Thick, 0, high, near, far, Surface.Tiles, Surface.Veneer, Surface.Ceiling, new Way('e', HallMiddle, HallDoor.x, HallDoor.y), new Way('w', HallMiddle, 176, 170));
            b.Box(V(CourtEnd, high + Thick, near + Thick), V(HallEnd - Thick, high + 160, far - Thick), Surface.Brick, Surface.Roof, false);
            b.Solid(V(CourtEnd, high, -4500), V(CourtEnd - 20, 3000, -5100));
            // The outside of it's a wall like any other.
            foreach (var (z0, z1, y) in new[] { (-4500f, HallMiddle + 55, 0f), (HallMiddle - 55, -5100f, 0f), (HallMiddle + 55, HallMiddle - 55, 130f) }) b.Trim(V(CourtEnd, y, z0), V(CourtEnd + 4, high + Thick, z1), Surface.Brick, Surface.Brick);
            b.Windows(V(CourtEnd + 4, 0, -4520), V(CourtEnd + 4, 0, -5080), Vector3.right, 260, 460, 3);
            b.Words("CUSTOMER SERVICE", V(CourtEnd + 4, 164, HallMiddle), Vector3.right, 20, new Color(0.85f, 0.78f, 0.6f));
            b.Words("PLEASE HAVE YOUR NUMBER READY", V(CourtEnd + 4, 144, HallMiddle), Vector3.right, 8, new Color(0.7f, 0.62f, 0.45f));
            b.Light(V(CourtEnd + 60, 190, HallMiddle));

            // What's behind the counter: the man himself.
            const float back = HallEnd - Thick - deep;
            b.Box(V(back - Thick, -Thick, HallMiddle + 116), V(HallEnd - Thick, 0, HallMiddle - 116), Surface.Carpet, Surface.Carpet, false);
            b.Box(V(back - Thick, 190, HallMiddle + 116), V(HallEnd - Thick, 190 + Thick, HallMiddle - 116), Surface.Ceiling, Surface.Roof, false);
            b.Wall('n', back - Thick, HallEnd - Thick, HallMiddle + 100, 0, 190, Surface.Veneer);
            b.Wall('f', back - Thick, HallEnd - Thick, HallMiddle - 100, 0, 190, Surface.Veneer);
            b.Wall('w', HallMiddle - 100, HallMiddle + 100, back, 0, 190, Surface.Veneer);
            b.Box(V(back + 40, 0, HallMiddle + 60), V(HallEnd - Thick, 22, HallMiddle - 60), Surface.Carpet, Surface.Carpet);
            b.Model("Chairman", V(back + 112, 22, HallMiddle), 90, 1.25f);
            b.Model("Vigil", V(back + 100, 0, HallMiddle + 82), 40);
            b.Words("OUR FOUNDER", V(back, 158, HallMiddle), Vector3.right, 15, new Color(0.8f, 0.6f, 0.28f));
            b.Words("BACK IN FIVE MINUTES", V(back, 138, HallMiddle), Vector3.right, 9, new Color(0.7f, 0.62f, 0.45f));
            b.Model("Hatch", V(HallEnd + 10, 0, HallMiddle), 90);
            b.Solid(V(HallEnd, 0, HallMiddle + 116), V(HallEnd + 42, 47, HallMiddle - 116));
            b.Solid(V(HallEnd, 0, HallMiddle + 112), V(HallEnd + 14, 300, HallMiddle - 112));

            // Pews, and the way up between them. The front half's his.
            b.Trim(V(HallEnd + 44, 0, HallMiddle + 58), V(CourtEnd - Thick, 1, HallMiddle - 58), Surface.Carpet, Surface.Carpet);
            for (var i = 0; i < 4; i++) foreach (var s in new[] { -1, 1 }) b.Thing("Seats", V(CourtEnd - 190 - 96 * i, 0, HallMiddle + 200 * s), new(240, 34, 36), 90);
            b.Thing("TicketMachine", V(CourtEnd - 34, 0, HallMiddle + 110), new(52, 88, 34), -90);
            b.Model("WallClock", V(HallEnd + 1, 190, HallMiddle + 190), 90, 0.8f);
            foreach (var x in new[] { -3080, -3720 })
            {
                b.Model("Chandelier", V(x, high, HallMiddle), 0, 1.3f);
                b.Light(V(x, high - 130, HallMiddle), 1.2f);
            }
            var gilt = new Color(0.8f, 0.6f, 0.28f);
            foreach (var (s, words, x) in new[] { (1, "YOUR CALL IS IMPORTANT TO US", -3400f), (-1, "BLESSED ARE THOSE WHO HOLD", -3400f) })
            {
                var wall = HallMiddle + 400 * s;
                b.Trim(V(HallEnd, 250, wall), V(CourtEnd - Thick, 334, wall - 26 * s), Surface.Planks, Surface.Planks);
                b.Words(words, V(x, 292, wall - 26 * s), Vector3.forward * s, 34, gilt);
                // Pillars, with candles left at the foot of them.
                for (var i = 0; i < 5; i++)
                {
                    var at = HallEnd + 130 + 280 * i;
                    b.Box(V(at - 20, 0, wall), V(at + 20, high, wall - 22 * s), Surface.Veneer);
                    b.Model("Vigil", V(at + 44, 0, wall - 26 * s), 60 * i);
                    if (i % 2 == 0) b.Light(V(at + 44, 46, wall - 70 * s), 0.55f);
                }
            }
            foreach (var s in new[] { -1, 1 }) b.Model("Vigil", V(HallEnd + 40, 0, HallMiddle + 160 * s), 70, 1.3f);
            b.Light(V(HallEnd + 190, 330, HallMiddle));
            b.Light(V(HallEnd - 24, 128, HallMiddle + 70), 0.45f);
            b.Words("PLEASE TAKE A NUMBER\nAND KNEEL", V(CourtEnd - Thick, 190, HallMiddle), Vector3.left, 20, gilt);
        }

        /// The staff awards: in at the stage door, on in front of everybody, and out through the foyer.
        static void BuildTheatre(LevelBuilder b)
        {
            const float left = -1900, right = -400, middle = -1150, high = 600, stage = -5750, house = -6600, curtain = -5600, thick = 40;
            // The shell. Three doors out of the front, one in at the back.
            b.Ground(V(left, 0, Shut), V(right, high + 100, Shut - thick), Surface.Brick, Surface.Roof, (V(-1270, 0, Shut), V(-1130, 128, Shut - thick)));
            b.Ground(V(left, 0, Front + thick), V(right, high + 100, Front), Surface.Brick, Surface.Roof, (V(-1390, 0, Front + thick), V(-1250, 140, Front)), (V(-1220, 0, Front + thick), V(-1080, 140, Front)), (V(-1050, 0, Front + thick), V(-910, 140, Front)));
            foreach (var (x, s) in new[] { (left, 1), (right, -1) })
            {
                b.Box(V(x, 0, Shut - thick), V(x + s * thick, high + 100, Front + thick), Surface.Brick, Surface.Roof);
                b.Trim(V(x + s * thick, -100, stage), V(x + s * (thick + 6), 170, house), Surface.Cabin, Surface.Cabin);
                b.Trim(V(x + s * thick, 170, stage), V(x + s * (thick + 14), 184, house), Surface.Planks, Surface.Planks);
                b.Trim(V(x + s * thick, 184, stage), V(x + s * (thick + 4), high, house), Surface.Carpet, Surface.Carpet);
                b.Box(V(x + s * thick, -140, stage), V(x + s * (thick - 40), 0, house), Surface.Concrete);
                foreach (var (z, y) in new[] { (-5920, 150), (-6130, 190), (-6340, 230) }) b.Model("OperaBox", V(x + s * (thick + 6), y, z), s > 0 ? 90 : -90);
            }
            b.Box(V(left, high, Shut), V(right, high + 40, Front), Surface.Planks, Surface.Roof, false);

            // Backstage: ropes, flats, and what's waiting to go on.
            b.Trim(V(left + thick, 0, Shut), V(right - thick, 1.5f, stage), Surface.Planks, Surface.Planks);
            foreach (var (x, z, wide) in new[] { (-1560, -5150, 260), (-820, -5130, 220), (-1180, -5230, 300) })
            {
                b.Box(V(x - wide / 2, 0, z), V(x + wide / 2, 230, z - 8), Surface.Planks);
                foreach (var s in new[] { -1, 1 }) b.Slope(V(x + s * wide / 3, 0, z + 70), V(x + s * wide / 3, 150, z + 6), 8, Surface.Planks);
            }
            b.Crate(-1740, 0, -5060, 80);
            b.Crate(-1660, 0, -5070, 56);
            b.Thing("Uplight", V(-560, 0, -5080), new(24, 80, 24));
            foreach (var (x, z) in new[] { (-700, -5050), (-1780, -5320) }) b.Family(V(x, 0, z), x, 1);
            b.Hang(V(middle, 330, -5080));

            // The arch, and the curtains drawn back from it.
            b.Ground(V(left + thick, 0, curtain), V(right - thick, high, curtain - 30), Surface.Slabs, Surface.Slabs, (V(middle - 420, 0, curtain), V(middle + 420, 440, curtain - 30)));
            foreach (var s in new[] { -1, 1 })
            {
                b.Trim(V(middle + s * 420, 0, curtain - 26), V(middle + s * 460, 470, curtain - 44), Surface.Planks, Surface.Planks);
                b.Model("Curtain", V(middle + s * 420, 0, curtain + 20), 0, new Vector3(-s, 0.98f, 1));
                b.Model("Curtain", V(middle + s * 760, 0, -5420), 0, new Vector3(-s, 1.1f, 1));
            }
            b.Trim(V(middle - 460, 440, curtain - 26), V(middle + 460, 474, curtain - 44), Surface.Planks, Surface.Planks);
            b.Model("StageSign", V(middle, 430, -5570));
            b.Thing("Lectern", V(middle - 130, 0, -5690), new(44, 54, 34));
            foreach (var x in new[] { -1480, -1330, -970, -820 }) b.Light(V(x, 60, stage + 20));
            for (var x = middle - 420; x <= middle + 420; x += 70) b.Trim(V(x - 10, 1, stage + 14), V(x + 10, 10, stage), Surface.Plates, Surface.Plates);

            foreach (var x in new[] { left + thick + 45, right - thick - 45 }) // steps up to it, either side
                for (var k = 1; k < 6; k++) b.Box(V(x - 45, -100, stage - 28 * (k - 1)), V(x + 45, -17 * k, stage - 28 * k), Surface.Planks, Surface.Planks);

            b.Trim(V(left + thick, -100, stage), V(right - thick, -2, stage - 3), Surface.Planks, Surface.Planks);

            // The stalls, rising to the back, in two blocks of seats with a way down the middle and the sides.
            float Rake(float z) => -100 * Mathf.InverseLerp(house, stage, z);
            b.Slope(V(middle, -100, stage), V(middle, 0, house), right - left - 2 * thick, Surface.Carpet, 40, true);
            for (var z = -5900f; z > -6420; z -= 104)
                foreach (var x in new[] { -1590, -1340, -960, -710 })
                {
                    var y = Rake(z);
                    b.Model("Seats", V(x, y, z));
                    b.Solid(V(x - 120, y - 10, z + 18), V(x + 120, y + 34, z - 18));
                }
            b.Model("Chandelier", V(middle, high, -6080), 0, 1.7f);
            b.Light(V(middle, 330, -6080));

            // The circle, over the back of the stalls; up to it from the foyer.
            b.Box(V(left + thick, 226, -6300), V(right - thick, 240, house - 30), Surface.Planks, Surface.Carpet, false);
            b.Box(V(left + thick, 240, -6300), V(right - thick, 272, -6312), Surface.Cabin, Surface.Planks, false);
            foreach (var x in new[] { -1650, -1400, -900, -650 }) b.Thing("Seats", V(x, 240, -6400), new(240, 34, 36));
            // The foyer.
            b.Ground(V(left + thick, 0, house), V(right - thick, high, house - 30), Surface.Slabs, Surface.Slabs,
                (V(middle - 180, 0, house), V(middle + 180, 150, house - 30)), (V(left + 60, 240, house), V(left + 180, 380, house - 30)), (V(right - 60, 240, house), V(right - 180, 380, house - 30)));
            b.Trim(V(left + thick, 0, house), V(right - thick, 1.5f, Front), Surface.Marble, Surface.Marble);
            b.Trim(V(middle - 90, 0, house + 20), V(middle + 90, 2.5f, Front), Surface.Carpet, Surface.Carpet);
            foreach (var s in new[] { -1, 1 })
            {
                var end = s < 0 ? left + thick : right - thick;
                b.Box(V(end, 226, house - 30), V(end - s * 140, 240, house - 150), Surface.Slabs, Surface.Carpet, false);
                for (var k = 0; k < 15; k++) b.Box(V(end - s * (140 + 28 * k), 0, house - 30), V(end - s * (168 + 28 * k), 240 - 16 * (k + 1) + 1, house - 150), Surface.Slabs, Surface.Carpet, false);
                b.Thing("Uplight", V(middle + s * 220, 0, -6830), new(24, 80, 24));
                b.Light(V(middle + s * 220, 110, -6810));
                foreach (var x in new[] { 330, 560 }) b.Model("PosterHeart", V(middle + s * x, 60, Front + thick + 1), 180);
            }
            b.Model("Chandelier", V(middle, high, -6760), 0, 1.2f);
        }

        /// A square with a statue in it. One of them isn't finished, and the way out has an armoured car in it.
        static void BuildSquare(LevelBuilder b)
        {
            const float left = -1900, right = 900;
            b.Trim(V(left, 0, Front), V(right, 1.5f, Down), Surface.Paving, Surface.Paving);
            b.Model("Marquee", V(-1150, 0, Front));
            b.Solid(V(-1410, 150, Front), V(-890, 200, Front - 100));
            b.Light(V(-1150, 130, Front - 60));
            foreach (var x in new[] { -1650, -650 }) b.Model("Banner", V(x, 600, Front), 0, 1.2f);
            foreach (var x in new[] { -1780, -1520, -780, -520 }) b.Trim(V(x - 20, 0, Front), V(x + 20, 660, Front - 14), Surface.Slabs, Surface.Slabs);
            for (var k = 0; k < 4; k++) if (k != 2) Lot(b, V(-250 + 300 * k, 0, Front), 0, k + 2, 520 + 60 * (k % 3), 400);
            b.Ground(V(FromSquare - 150, 0, ArcadeTo - 40), V(FromSquare + 150, 640, Front), Surface.Brick, Surface.Roof, (V(FromSquare - 125, 0, ArcadeTo - 40), V(FromSquare + 125, 200, Front)));
            Mouth(b, FromSquare, Front, 1);
            b.Box(V(800, 0, Front), V(1250, 640, Front - 160), Surface.Brick, Surface.Roof);
            b.Solid(V(right, 640, Front), V(right + 20, 3000, Down));
            for (var k = 0; k < 6; k++)
            {
                Lot(b, V(left, 0, Front - 150 - 300 * k), 90, k * 2 + 3, 500 + 70 * (k * 2 % 3), 300);
                if (k is not (2 or 3)) Lot(b, V(right, 0, Front - 310 - 300 * k), -90, k + 1, 480 + 70 * (k % 3), 300); // that's the way to the tower
            }
            b.Box(V(right, -60, PlazaMiddle + 300), V(Plaza, 0, PlazaMiddle - 300), Surface.Concrete, Surface.Paving, false);
            foreach (var z in new[] { PlazaMiddle + 270, PlazaMiddle - 270 }) StreetLamp(b, right + 40, z);
            foreach (var x in new[] { left, right }) // round the corners' roofs, and on past them
            {
                var s = Mathf.Sign(x);
                b.Solid(V(x, 0, Down + 290), V(x + s * 10, 3000, Down - 300));
                b.Solid(V(x, 560, Down - 30), V(x + s * 300, 3000, Down - 40));
                b.Solid(V(x + s * 290, 560, Down + 310), V(x + s * 300, 3000, Down - 40));
            }
            b.Solid(V(800, 480, Front + 400), V(810, 3000, Front));
            foreach (var x in new[] { left, right }) b.Box(V(x, 0, Down + 300 - (x == right ? 10 : 0)), V(x + Mathf.Sign(x) * 300, 560, Down - 40), Surface.Brick, Surface.Roof);
            for (var k = 0; k < 4; k++)
            {
                Lot(b, V(-850 - 300 * k, 0, Down), 180, k + 4, 480 + 60 * (k % 3), 300);
                Lot(b, V(-150 + 300 * k, 0, Down), 180, k * 2, 500 + 60 * ((k + 1) % 3), 300);
            }
            b.Solid(V(left, 700, Front), V(right, 3000, Front + 20));
            b.Solid(V(left - 20, 640, Front), V(left, 3000, Down));
            b.Solid(V(left, 640, Down), V(right, 3000, Down - 20));
            b.Solid(V(left, 0, Front + 10), V(left - 300, 3000, Front));
            b.Solid(V(right, 640, Front - 150), V(1250, 3000, Front - 160));
            b.Solid(V(Gate - 200, 480, Down), V(Gate + 200, 3000, Down - 300)); // over the way down to the trains

            Bill(b, V(-745, 66, Down + 20), 180);

            // Tom Morrow, so far.
            const float sx = -500, sz = -7850;
            b.Trim(V(sx - 240, 0, sz + 240), V(sx + 240, 6, sz - 240), Surface.Concrete, Surface.Concrete, true);
            b.Box(V(sx - 170, 0, sz + 170), V(sx + 170, 16, sz - 170), Surface.Slabs);
            b.Thing("Plinth", V(sx, 16, sz), new(170, 84, 170), 180);
            b.Model("Scaffold", V(sx, 16, sz), 180);
            foreach (var s in new[] { -1, 1 })
                foreach (var t in new[] { -1, 1 }) b.Solid(V(sx + s * 122 - 5, 16, sz + t * 122 + 5), V(sx + s * 122 + 5, 340, sz + t * 122 - 5), true);
            foreach (var (x, z) in new[] { (-1300, -7350), (300, -7350), (-1300, -8350), (330, -8450) }) StreetLamp(b, x, z);
            foreach (var (x, z, yaw) in new[] { (-1000, -7850, 90), (0, -7850, -90), (-500, -7450, 0) }) b.Thing("Bench", V(x, 0, z), new(130, 34, 40), yaw);
            // Something to get behind.
            foreach (var (x, z, yaw) in new[] { (-1000, -8250, 10), (-860, -8280, -6), (-400, -8330, 4), (150, -8480, -12), (-1350, -7900, 80), (420, -7700, 95), (-300, -7300, 0), (-160, -7310, 7) })
                b.Thing("Barrier", V(x, 0, z), new(130, 42, 20), yaw);
            b.Car(620, -8200, 1);
            b.Car(-1650, -8050, 3);
            b.Thing("PhoneBox", V(780, 0, -7120), new(54, 118, 54), -90);
            b.Thing("PoliceVan", V(-160, 0, -8490), new(80, 88, 196));
            b.Thing("PoliceVan", V(-1250, 0, -8700), new(80, 88, 196), 60);
            b.Light(V(-160, 70, -8375));
            b.Model("MetroSign", V(Gate, 0, Down + 40), 180);
            foreach (var s in new[] { -1, 1 }) b.Solid(V(Gate + s * 158 - 8, 0, Down + 50), V(Gate + s * 158 + 8, 250, Down + 30), true);
        }

        /// Down the steps, through the turnstiles.
        static void BuildHall(LevelBuilder b)
        {
            const float half = 200, foot = Down - 32 * 13, left = -1100, right = 100, end = -10200, high = 110;
            for (var k = 0; k < 13; k++) b.Box(V(Gate - half, Hall - 16, Down - 32 * k), V(Gate + half, -16 * (k + 1), Down - 32 * (k + 1)), Surface.Slabs, Surface.Slabs, false);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(Gate + s * half, Hall, Down), V(Gate + s * (half + 40), 480, foot), Surface.Tiles, Surface.Brick, false);
                b.Slope(V(Gate + s * (half - 12), Hall + 36, foot), V(Gate + s * (half - 12), 36, Down), 5, Surface.Plates, 5, true);
            }
            b.Box(V(Gate - half, 250, Down), V(Gate + half, 480, Down - 40), Surface.Tiles, Surface.Roof, false);
            for (var k = 0; k < 4; k++) b.Box(V(Gate - half, 250 - 36 * k, Down - 40 - 94 * k), V(Gate + half, 480, Down - 134 - 94 * k), Surface.Tiles, Surface.Roof, false);
            b.Light(V(Gate, 200, Down - 90));

            b.Box(V(left, Hall - 40, foot), V(right, Hall, end), Surface.Tiles, Surface.Marble, false);
            b.Box(V(left, high, foot), V(right, high + 40, end), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(left - 40, Hall, foot), V(left, high, end), Surface.Tiles, Surface.Tiles, false);
            foreach (var (x0, x1) in new[] { (left, Gate - half), (Gate + half, right) }) b.Box(V(x0, Hall, foot + 40), V(x1, high, foot), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(Gate - half, 100, foot + 6), V(Gate + half, high + 40, foot), Surface.Tiles, Surface.Tiles, false);
            // And a wall across the foot of the steps, with a gate in it: see City.
            foreach (var s in new[] { -1, 1 }) b.Box(V(Gate + s * half, Hall, foot), V(Gate + s * (half + 16), high, foot - 76), Surface.Tiles, Surface.Tiles, false);
            b.Ground(V(Gate - half, Hall, foot - 60), V(Gate + half, high, foot - 76), Surface.Tiles, Surface.Tiles, (V(Gate - 90, Hall, foot - 60), V(Gate + 90, Hall + 140, foot - 76)));
            b.Words("CLOSED 1959", V(Gate, Hall + 196, foot - 60), Vector3.back, 30, new Color(0.8f, 0.72f, 0.55f));
            b.Words("THERE IS NO LINE. THERE WAS NEVER A LINE", V(Gate, Hall + 164, foot - 60), Vector3.back, 10, new Color(0.8f, 0.72f, 0.55f));
            // Lost property, through a hatch nobody's minding.
            b.Ground(V(right, Hall, foot), V(right + 30, high, end), Surface.Tiles, Surface.Tiles, (V(right, Hall + 44, -9560), V(right + 30, Hall + 130, -9700)));
            b.Box(V(right + 30, Hall - 40, -9450), V(right + 330, Hall, -9850), Surface.Concrete, Surface.Planks, false);
            b.Box(V(right + 30, Hall + 170, -9450), V(right + 330, high, -9850), Surface.Concrete, Surface.Concrete, false);
            b.Box(V(right + 330, Hall, -9450), V(right + 360, high, -9850), Surface.Brick, Surface.Brick, false);
            foreach (var z in new[] { -9420, -9850 }) b.Box(V(right + 30, Hall, z), V(right + 360, high, z - 30), Surface.Brick, Surface.Brick, false);
            foreach (var z in new[] { -9500, -9800 })
            {
                b.Box(V(right + 90, Hall, z + 20), V(right + 300, Hall + 6, z - 20), Surface.Plates, Surface.Planks);
                foreach (var y in new[] { 48, 96, 140 }) b.Box(V(right + 90, Hall + y, z + 20), V(right + 300, Hall + y + 4, z - 20), Surface.Planks, Surface.Planks, false);
                for (var k = 0; k < 5; k++) b.Crate(right + 110 + 42 * k, Hall + (k % 3) switch { 0 => 6, 1 => 52, _ => 100 }, z, 26);
            }
            b.Thing("Cargo", V(right + 290, Hall, -9600), new(60, 80, 48), 200);
            b.Light(V(right + 180, Hall + 150, -9650));

            // The turnstiles, and a rail to either side of them.
            const float gates = -9800;
            for (var k = 0; k < 6; k++) b.Thing("Turnstile", V(Gate - 250 + 100 * k, Hall, gates), new(40, 42, 56), 180);
            foreach (var (x0, x1) in new[] { (left, Gate - 330), (Gate + 330, right) }) b.Box(V(x0, Hall, gates + 5), V(x1, Hall + 44, gates - 5), Surface.Plates, Surface.Plates);
            foreach (var (x, z) in new[] { (-850, -9600), (-150, -9600), (-850, -10020), (-150, -10020) })
            {
                b.Model("Column", V(x, Hall, z), 0, new Vector3(1, (high - Hall) / 460, 1));
                b.Solid(V(x - 26, Hall, z + 26), V(x + 26, high, z - 26));
            }
            foreach (var z in new[] { -9520, -9590, -9660 }) b.Thing("TicketMachine", V(left + 17, Hall, z), new(52, 88, 34), 90);
            foreach (var (z, name) in new[] { (-9950, "PosterGap"), (-10080, "PosterMan") }) b.Model(name, V(left, Hall + 50, z), 90);
            b.Model("PosterHeart", V(right, Hall + 50, -10020), -90);
            Bill(b, V(left, Hall + 66, -9790), 90);
            b.Model("TrainBoard", V(Gate, high - 10, -9900), 180);
            foreach (var (x, z) in new[] { (-500, -9560), (-850, -9900), (-150, -9900), (-500, -10120) }) b.Light(V(x, high - 60, z));
            foreach (var x in new[] { -1060, 60 }) b.Thing("Uplight", V(x, Hall, -10150), new(24, 80, 24));
            foreach (var (x0, x1) in new[] { (left - 40, Gate - 310), (Gate + 310, right + 40) }) b.Box(V(x0, Hall, end), V(x1, high, end - 40), Surface.Tiles, Surface.Tiles, false);
        }

        /// The escalators, the concourse round the end of the line, and the platform.
        static void BuildStation(LevelBuilder b)
        {
            const float left = -800, right = 290, half = 310, top = -10200, high = Metro + 470, wall = 40;
            var lip = V(Gate, Hall, top);
            var foot = V(Gate, Metro, Foot);
            b.Slope(foot, lip, 2 * half, Surface.Plates, 30, true);
            foreach (var x in new[] { -200, 0, 200 }) b.Model("Escalator", V(Gate + x, Hall, top));
            foreach (var x in new[] { -290, -100, 100, 290 }) b.Slope(foot + new Vector3(x, 34, 0), lip + new Vector3(x, 34, 0), Mathf.Abs(x) == 100 ? 66 : 22, Surface.Cabin, 36, true);
            b.Slope(foot + Vector3.up * 360, lip + Vector3.up * 330, 2 * half + 60, Surface.Tiles, 30, true);
            foreach (var s in new[] { -1, 1 }) b.Box(V(Gate + s * half, Metro, top), V(Gate + s * (half + wall), 160, Foot), Surface.Tiles, Surface.Tiles, false);
            for (var k = 0; k < 3; k++) b.Light(Vector3.Lerp(lip, foot, 0.2f + 0.3f * k) + Vector3.up * 230);
            for (var k = 0; k < 5; k++)
                foreach (var s in new[] { -1, 1 }) b.Model(new[] { "PosterHeart", "PosterGap", "PosterMan" }[(k + (s + 1) / 2) % 3], Vector3.Lerp(lip, foot, 0.12f + 0.18f * k) + new Vector3(s * half, 80, 0), -90 * s);

            // The concourse, and the platform on from it.
            b.Box(V(left, Metro - 60, Foot), V(right, Metro, Tail), Surface.Tiles, Surface.Marble, false);
            b.Box(V(left, Metro - 60, Tail), V(Edge, Metro, PlatformEnd), Surface.Tiles, Surface.Marble, false);
            b.Trim(V(Edge - 26, Metro, Tail), V(Edge, Metro + 1.5f, PlatformEnd), Surface.Hazard, Surface.Hazard);
            b.Trim(V(Edge, Metro, Tail + 26), V(right, Metro + 1.5f, Tail), Surface.Hazard, Surface.Hazard);
            b.Box(V(Edge, Metro - 100, Tail), V(right, Metro - 52, PlatformEnd), Surface.Concrete, Surface.Ballast, false);
            for (var z = Tail - 120; z > PlatformEnd; z -= 240) foreach (var x in new[] { Track, OtherTrack }) b.Model("Track", V(x, Metro - 52, z), 90);
            b.Box(V(left - wall, Metro, Foot), V(left, high, PlatformEnd), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(right, Metro - 60, Foot), V(right + wall, high, PlatformEnd), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(left, high, Foot + wall), V(right, high + wall, PlatformEnd), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(Gate + half, Metro, Foot + wall), V(right, high, Foot), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(Gate - half - wall, Metro + 330, Foot + wall), V(Gate + half + wall, high, Foot), Surface.Tiles, Surface.Tiles, false);
            b.Box(V(left, Metro, PlatformEnd), V(Edge - 8, high, PlatformEnd - wall), Surface.Tiles, Surface.Tiles, false);
            for (var x = -285; x < 285; x += 10) // the wall round the arch
            {
                var arch = 120 + 330 * Mathf.Sqrt(1 - Mathf.Pow(Mathf.Min(Mathf.Abs(x), Mathf.Abs(x + 10)) / 285f, 2));
                b.Trim(V(Tunnel + x, Metro + arch, PlatformEnd), V(Tunnel + x + 10, high, PlatformEnd - 12), Surface.Tiles, Surface.Tiles);
            }
            // The mouth of the tunnel. The rest of it is City's, or nobody could find their way through the train it comes out as.
            b.Solid(V(Track + 131, Metro - 60, PlatformEnd), V(right, high, PlatformEnd - 20));
            foreach (var s in new[] { -1, 1 }) b.Thing("Barrier", V(s < 0 ? -240 : OtherTrack, Metro, Tail + 24), new(130, 42, 20));

            for (var z = Tail - 40; z > PlatformEnd; z -= 330)
            {
                b.Model("Column", V(-420, Metro, z), 0, new Vector3(1, 470 / 460f, 1));
                b.Solid(V(-446, Metro, z + 26), V(-394, high, z - 26));
                b.Light(V(-560, Metro + 300, z - 165));
            }
            foreach (var x in new[] { -650, -330, 0 }) b.Light(V(x, Metro + 300, -11300));
            foreach (var z in new[] { -11750, -12300, -12850 })
            {
                b.Model("LineSign", V(left, Metro + 190, z), 90);
                b.Model("LineSign", V(right, Metro + 190, z), -90);
                b.Thing("Bench", V(left + 26, Metro, z), new(130, 34, 40), 90);
            }
            foreach (var (z, name) in new[] { (-11600, "PosterGap"), (-11900, "PosterMan"), (-12150, "PosterHeart"), (-12500, "PosterGap"), (-12700, "PosterMan"), (-13020, "PosterHeart") }) b.Model(name, V(left, Metro + 50, z), 90);
            foreach (var (z, name) in new[] { (-11950, "PosterHeart"), (-12100, "PosterMan"), (-12600, "PosterGap") }) b.Model(name, V(right, Metro + 60, z), -90, 1.3f);
            foreach (var z in new[] { -11620, -12700 }) b.Model("TrainBoard", V(-560, high, z), 180, new Vector3(1, 1.6f, 1));
            foreach (var (x, z) in new[] { (-640, -12020), (-600, -12480), (-350, -11360), (80, -11260) }) b.Thing("Cargo", V(x, Metro, z), new(60, 80, 48), x + z);
            b.Thing("Barrier", V(-620, Metro, -11980), new(130, 42, 20), 6);
            foreach (var x in new[] { -760, 250 }) b.Thing("Uplight", V(x, Metro, -11150), new(24, 80, 24));
        }

        /// Five carriages and a cab. Only what's needed to bump into; the models show the rest.
        static void BuildTrain(LevelBuilder b)
        {
            const float half = 130, inner = 119, length = 360, roof = 165, ceiling = 146, door = 34, lintel = 124;
            var names = new[] { "CarCommuter", "CarCommuter", "CarBuffet", "CarPost", "CarClosed", "CarGuards" };
            for (var i = 0; i < 5; i++)
            {
                var car = i;
                void Block(float x0, float x1, float y0, float y1, float z0, float z1) => b.Solid(Aboard(car, x0, y0, z0), Aboard(car, x1, y1, z1), true);
                b.Model(names[i == 0 ? 0 : i + 1], Aboard(i, 0, 0, 0));
                Block(-half, half, -30, 0, -length, length);
                foreach (var s in new[] { -1, 1 })
                {
                    Block(s * inner, s * half, 0, roof, -length, length);
                    foreach (var e in new[] { -1, 1 }) Block(s * door, s * inner, 0, roof, e * length, e * (length - 10));
                }
                foreach (var e in new[] { -1, 1 })
                {
                    Block(-door, door, lintel, roof, e * length, e * (length - 10));
                    // The post's front door is locked, the next one's shut at both ends, and the guards keep theirs so.
                    if (i == 3 || (i == 2 && e > 0) || (i == 4 && e < 0)) Block(-door, door, 0, lintel, e * length, e * (length - 10));
                }
                // The roof, with a hatch in it where the post comes in and where the guards get out.
                if (i is 2 or 4)
                {
                    var hatch = i == 2 ? 250 : -260;
                    Block(-half, half, ceiling, roof, -length, hatch - 45);
                    Block(-half, half, ceiling, roof, hatch + 45, length);
                    foreach (var s in new[] { -1, 1 }) Block(s * 45, s * half, ceiling, roof, hatch - 45, hatch + 45);
                }
                else Block(-half, half, ceiling, roof, -length, length);
                // Between this one and the next: a floor, and bellows to keep you off the line.
                Block(-60, 60, -30, 0, length, length + 40);
                Block(-60, 60, lintel, lintel + 20, length, length + 40);
                foreach (var s in new[] { -1, 1 }) Block(s * door, s * 60, 0, lintel, length, length + 40);
                if (i != 3) b.Light(Aboard(i, 0, 112, -170));
                if (i != 3) b.Light(Aboard(i, 0, 112, 170));

                switch (i)
                {
                    case 0:
                        foreach (var s in new[] { -1, 1 })
                            foreach (var e in new[] { -1, 1 })
                            {
                                Block(s * 80, s * inner, 0, 20, e * 60, e * 300);
                                Block(s * 112, s * inner, 20, 48, e * 60, e * 300);
                            }
                        break;
                    case 1:
                        Block(-inner, -56, 0, 44, -204, 164);
                        foreach (var z in new[] { -220, 0, 220 }) Block(56, inner, 0, 30, z - 22, z + 22);
                        break;
                    case 2:
                        foreach (var s in new[] { -1, 1 })
                            foreach (var (z0, z1) in new[] { (-220, -104), (-100, 18), (60, 178) }) Block(s * 76, s * inner, 0, 104, z0, z1);
                        Block(-80, 80, 0, 100, 300, 350);
                        Block(-60, 60, 0, 26, 190, 214);
                        Block(-60, 60, 0, 52, 214, 300);
                        break;
                    case 4:
                        Block(-inner, -70, 0, 24, -300, -62);
                        Block(90, inner, 0, 96, -260, -60);
                        Block(-35, 35, 0, 30, 38, 82);
                        break;
                }
            }
            b.Model("CarCab", Aboard(5, 0, 0, 0));
            void Cab(float x0, float x1, float y0, float y1, float z0, float z1) => b.Solid(Aboard(5, x0, y0, z0), Aboard(5, x1, y1, z1), true);
            Cab(-half, half, -30, 0, -150, 150);
            Cab(-half, half, ceiling, roof, -150, 150);
            foreach (var s in new[] { -1, 1 })
            {
                Cab(s * inner, s * half, 0, roof, -150, 150);
                Cab(s * door, s * inner, 0, roof, -150, -140);
            }
            Cab(-door, door, lintel, roof, -150, -140);
            Cab(-half, half, 0, 46, 78, 150);
            Cab(-half, half, 46, roof, 112, 150);
            b.Light(Aboard(5, 0, 118, -40));

            // Nobody gets off early.
            float z2 = Tail, z3 = Carriage(5) - 160;
            b.Solid(V(Track - 134, Metro - 60, z2), V(Track - 150, Metro + 700, z3));
            b.Solid(V(OtherTrack + 132, Metro + 100, z2), V(OtherTrack + 150, Metro + 700, z3));
            b.Solid(V(Track - 150, Metro + 430, z2), V(OtherTrack + 150, Metro + 470, z3));
            b.Solid(V(Track - 150, Metro + roof, Carriage(5) + 100), V(OtherTrack + 150, Metro + 470, Carriage(5) + 90));
            b.Solid(V(Track - 150, Metro + roof, z2), V(OtherTrack + 150, Metro + 470, z2 - 10));
        }

        /// The end of the line, under the tower, and up the steps to the staff lift.
        static void BuildOffice(LevelBuilder b)
        {
            const float wide = 700, top = OfficeFloor + 520, end = Landing + 416, back = Landing - 244, wall = 40;
            b.Box(V(-wide, OfficeFloor - 60, Buffers + 700), V(wide, OfficeFloor, end), Surface.Marble, Surface.Marble, false);
            b.Box(V(-wide, top, Buffers + 700), V(wide, top + wall, back), Surface.Slabs, Surface.Roof, false);
            foreach (var s in new[] { -1, 1 }) b.Box(V(s * wide, OfficeFloor, Buffers + 700), V(s * (wide + wall), top, back), Surface.Slabs, Surface.Slabs, false);
            b.Box(V(-wide, OfficeFloor, Buffers + 740), V(wide, top, Buffers + 700), Surface.Tiles, Surface.Tiles, false);
            // It didn't stop.
            const float wreck = Buffers + 60;
            b.Model("CarCab", V(-40, OfficeFloor - 6, wreck), 9);
            b.Collide(V(-40, OfficeFloor + 80, wreck), new(262, 170, 300), Quaternion.Euler(0, 9, 0), true);
            b.Model("CarGuards", V(-150, OfficeFloor - 6, wreck + 520), 13);
            b.Collide(V(-150, OfficeFloor + 80, wreck + 520), new(262, 170, 720), Quaternion.Euler(0, 13, 0), true);
            foreach (var (x, z, yaw) in new[] { (-210, -110, 20), (120, -130, 150), (-60, -190, 80), (200, 60, 100), (-290, 80, 40) })
            {
                b.Model("Rubble", V(x, OfficeFloor, wreck + z), yaw);
                b.Solid(V(x - 50, OfficeFloor, wreck + z + 40), V(x + 50, OfficeFloor + 22, wreck + z - 40));
            }
            b.Solid(V(-wide, OfficeFloor, wreck + 170), V(-170, top, wreck + 160));
            b.Solid(V(100, OfficeFloor, wreck + 170), V(wide, top, wreck + 160));

            b.Trim(V(-120, OfficeFloor, wreck - 200), V(120, OfficeFloor + 1.5f, end), Surface.Carpet, Surface.Carpet);
            for (var z = -17500; z > -18250; z -= 240)
                foreach (var x in new[] { -480, -240, 240, 480 })
                {
                    b.Model("Column", V(x, OfficeFloor, z), 0, new Vector3(1.1f, 520 / 460f, 1.1f));
                    b.Solid(V(x - 29, OfficeFloor, z + 29), V(x + 29, top, z - 29));
                }
            b.Thing("Reception", V(0, OfficeFloor, -17950), new(320, 46, 60), 180);
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var z in new[] { -17620, -18100 })
                {
                    b.Model("Banner", V(s * wide, OfficeFloor + 470, z), -90 * s, 1.1f);
                    b.Thing("Uplight", V(s * 640, OfficeFloor, z + 120), new(24, 80, 24));
                    b.Light(V(s * 600, OfficeFloor + 130, z + 120));
                }
                foreach (var z in new[] { -17750, -17980 }) b.Thing("Bench", V(s * 620, OfficeFloor, z), new(130, 34, 40), -90 * s);
            }
            b.Model("Chandelier", V(0, top, -17820), 0, 1.5f);
            b.Light(V(0, top - 260, -17820));

            // Up, the whole width of it, to where the staff come in.
            for (var k = 0; k < 13; k++) b.Box(V(-wide, OfficeFloor - 60, end - 32 * k), V(wide, OfficeFloor + 16 * (k + 1), end - 32 * (k + 1)), Surface.Slabs, Surface.Slabs, false);
            b.Box(V(-wide, OfficeFloor - 60, Landing), V(wide, 0, back), Surface.Slabs, Surface.Marble, false);
            b.Trim(V(-120, 0, Landing), V(120, 1.5f, back), Surface.Carpet, Surface.Carpet);
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 240, OfficeFloor, end - 120), V(s * 270, top, end - 150), Surface.Slabs, Surface.Slabs, false);
                b.Thing("TicketMachine", V(s * 300, 0, back + 17), new(52, 88, 34), 180);
                b.Model("PosterHeart", V(s * 460, 60, back), 180);
                b.Light(V(s * 300, 200, Landing - 100));
            }
            b.Ground(V(-wide - wall, 0, back), V(wide + wall, top, back - Thick), Surface.Slabs, Surface.Slabs, (V(-48, 0, back), V(48, 114, back - Thick)));
            b.Model("LiftFrame", V(0, 0, back), 180);
            b.Words("STAFF ENTRANCE", V(0, 196, back), Vector3.back, 34, new Color(0.62f, 0.42f, 0.13f));
            b.Words("PLEASE BE ALIVE ON ARRIVAL", V(0, 160, back), Vector3.back, 12, new Color(0.1f, 0.07f, 0.05f));
            b.Light(V(0, 150, back + 60));
            Lift(b, StaffLift);
            b.Solid(V(-96, 0, StaffLift - PumpDump.Tower.Deep), V(96, 132, StaffLift - PumpDump.Tower.Deep - Thick), true);
        }

        /// In front of the tower. It's drawn going away from you, and stood where it goes by BuildCity.
        static void BuildPlaza(LevelBuilder b)
        {
            const float open = 1300, end = -PlazaDeep;
            b.Box(V(-open, -60, 0), V(open, 0, end), Surface.Concrete, Surface.Paving, false);
            foreach (var s in new[] { -1, 1 })
            {
                for (var k = 0; k < 7; k++) Lot(b, V(s * open, 0, -150 - 300 * k), -90 * s, k + s + 1, 500 + 70 * ((k + s + 3) % 3), 200);
                for (var k = 0; k < 4; k++) Lot(b, V(s * (450 + 300 * k), 0, 0), 0, k + s + 3, 480 + 60 * ((k + s + 3) % 3), 40);
                b.Solid(V(s * open, 480, 40), V(s * (open + 20), 3000, end - 60));
                b.Solid(V(s * 300, 440, 0), V(s * open, 3000, 20));
                foreach (var z in new[] { -434, -1034, -1634 }) StreetLamp(b, s * 640, z);
                foreach (var z in new[] { -584, -1234 })
                {
                    b.Box(V(s * 330, 0, z + 90), V(s * 480, 30, z - 90), Surface.Slabs, Surface.Grass);
                    b.Box(V(s * 330, 30, z + 90), V(s * 342, 44, z - 90), Surface.Slabs);
                }
                foreach (var (x, z, yaw) in new[] { (150, -334, 5), (420, -1434, -8), (900, -784, 80), (180, -1164, 0) }) b.Thing("Barrier", V(s * x, 0, z), new(130, 42, 20), yaw * s);
                b.Box(V(s * 600, 0, end), V(s * open, 620, end - 60), Surface.Slabs, Surface.Slabs);
                b.Solid(V(s * 600, 620, end - 50), V(s * (open + 200), 3000, end - 60));
                b.Box(V(s * open, 0, end + 94), V(s * (open + 60), 620, end - 60), Surface.Slabs, Surface.Slabs);
                b.Model("Banner", V(s * 900, 580, end), 180, 1.4f);
            }
            b.Thing("PoliceVan", V(700, 0, -234), new(80, 88, 196), 200);
            b.Trim(V(-120, 0, 0), V(120, 1.5f, end), Surface.Carpet, Surface.Carpet);
            b.Model("TowerDoors", V(0, 0, end), 180);
            b.Solid(V(-600, 0, end + 6), V(600, 3000, end - 60));
            foreach (var x in new[] { -200, 200 }) b.Light(V(x, 230, end + 110));
        }
    }
}
