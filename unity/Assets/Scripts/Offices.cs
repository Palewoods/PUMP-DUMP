using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The office. All of it. Every way out of a room leads to the start of another just the same, and which one is settled
    /// while there's a corner between you and it.
    public static partial class Levels
    {
        public const int Offices = 5;
        public const float OfficeApart = 1700;
        const float PlanFrom = -1500, PlanTo = -2560;

        static Floor TheOffice => new()
        {
            name = "2  THE OFFICE", words = "SECOND FLOOR. PEOPLE ASK HOW LONG THE CORRIDORS ARE. WE ASK WHY THEY'VE STOPPED WORKING",
            along = 5000, end = PlanTo - Thick - Tower.Deep, kind = typeof(Office), build = BuildTheOffice, music = "Foundry",
            staff = Clerks(), stops = new[] { V(0, 1, -1000), V(0, 1, PlanFrom - 40) },
            mood = Dim(new(0.3f, 0.31f, 0.29f), new(0.5f, 0.51f, 0.48f), new(0.93f, 1, 0.9f), 1.7f, 700),
        };

        static (int, Vector3)[] Clerks()
        {
            var all = new List<(int, Vector3)>();
            for (var i = 0; i < Offices; i++)
            {
                var x = OfficeApart * i;
                all.Add((19, V(x + 700, 0, -200)));
                all.Add((i % 2 == 0 ? 20 : 19, V(x + 1040, 0, -580)));
                if (i > 1) all.Add((20, V(x + 640, 0, -590)));
            }
            foreach (var (x, z, look) in new[] { (-420, -1750, 19), (420, -1800, 19), (-60, -2050, 20), (400, -2250, 18), (-400, -2300, 18), (60, -2450, 20), (-440, -2480, 19), (440, -2490, 19) }) all.Add((look, V(x, 0, z)));
            return all.ToArray();
        }

        static void BuildTheOffice(LevelBuilder b)
        {
            var ink = new Color(0.12f, 0.16f, 0.14f);
            void Skirt(float x0, float x1, float z0, float z1) => b.Trim(V(x0, 0, z0), V(x1, 9, z1), Surface.Veneer, Surface.Veneer);
            for (var i = 0; i < Offices; i++)
            {
                b.shift = Vector3.right * (OfficeApart * i);
                // In, round the corner, and into a room with three ways on.
                b.Room(-70, 70, 0, 130, i == 0 ? -Tower.Deep - Thick : -160, -460, Surface.Weave, Surface.White, Surface.Ceiling, new Way('n', 0), new Way('e', -390, 140, 130));
                b.Room(86, 560, 0, 130, -320, -460, Surface.Weave, Surface.White, Surface.Ceiling, new Way('w', -390, 140, 130), new Way('e', -390, 140, 130));
                b.Room(576, 1096, 0, 150, -130, -650, Surface.Weave, Surface.White, Surface.Ceiling, new Way('w', -390, 140, 130), new Way('n', 836), new Way('e', -390), new Way('f', 836));
                if (i == 0) b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick));
                else b.Doorway(V(0, 57, -160), Vector3.forward, 96, 114).name = "In" + i;
                b.Doorway(V(836, 57, -130), Vector3.forward, 96, 114).name = $"Out{i}0";
                b.Doorway(V(1096, 57, -390), Vector3.left, 96, 114).name = $"Out{i}1";
                b.Doorway(V(836, 57, -650), Vector3.back, 96, 114).name = $"Out{i}2";
                foreach (var s in new[] { -1, 1 }) Skirt(s * 70, s * 68, -170, s > 0 ? -320 : -460);
                Skirt(86, 560, -320, -322);
                Skirt(86, 560, -458, -460);
                b.Strip(V(0, 130, -270));
                b.Strip(V(240, 130, -390), 90);
                b.Strip(V(470, 130, -390), 90);
                b.Strip(V(710, 150, -390));
                b.Strip(V(960, 150, -390));
                foreach (var x in new[] { 200, 420 }) b.Picture("Door", V(x, 55, -320), Vector3.forward, 58);
                b.Words(new[] { "2.1", "2.1", "2.1", "2.1", "2.2" }[i], V(310, 80, -460), Vector3.back, 12, ink);
                Den(b, i, ink);
            }
            b.shift = Vector3.zero;

            // What it was all the way to.
            b.Room(-70, 70, 0, 130, -900, PlanFrom + 16, Surface.Weave, Surface.White, Surface.Ceiling, new Way('n', 0), new Way('f', 0, 140, 130));
            b.Doorway(V(0, 57, -900), Vector3.forward, 96, 114).name = "In5";
            foreach (var z in new[] { -1020, -1300 }) b.Strip(V(0, 130, z));
            b.Words("NEARLY THERE.\nEVERYBODY'S NEARLY THERE", V(-70, 80, -1180), Vector3.right, 9, ink);
            b.Room(-520, 520, 0, 190, PlanFrom, PlanTo, Surface.Carpet, Surface.White, Surface.Ceiling, new Way('n', 0, 140, 130), new Way('f', 0));
            b.Model("LiftFrame", V(0, 0, PlanTo), 180);
            foreach (var z in new[] { -1720, -2020, -2320 })
            {
                foreach (var x in new[] { -330, 0, 330 }) b.Strip(V(x, 190, z));
                foreach (var x in new[] { -340, -160, 160, 340 })
                {
                    b.Thing("OfficeDesk", V(x, 0, z), new(72, 32, 36), x > 0 ? 180 : 0);
                    b.Thing("OfficeChair", V(x, 0, z + (x > 0 ? 40 : -40) * -1), new(20, 24, 20), x > 0 ? 180 : 0);
                    b.Thing("Partition", V(x, 0, z - 64), new(72, 60, 5));
                }
            }
            foreach (var s in new[] { -1, 1 })
            {
                for (var k = 0; k < 5; k++) b.Thing("Cabinet", V(s * 500, 0, -2000 - 21 * k), new(20, 54, 28), -s * 90);
                b.Thing("OfficePlant", V(s * 480, 0, -1550), new(24, 50, 24));
                b.Thing("Copier", V(s * 470, 0, -2440), new(46, 44, 30), -s * 90);
                b.Thing("Cooler", V(s * 120, 0, PlanTo + 14), new(16, 58, 16));
            }
            b.Words("EMPLOYEE OF THE MONTH:\nTHE BUILDING", V(-250, 110, PlanTo), Vector3.back, 13, ink);
        }

        /// What's in the middle of each.
        static void Den(LevelBuilder b, int which, Color ink)
        {
            switch (which)
            {
                case 0:
                    foreach (var (x, z, yaw) in new[] { (800, -360, 90f), (872, -360, -90f), (800, -432, 90f), (872, -432, -90f) }) b.Thing("OfficeDesk", V(x, 0, z), new(72, 32, 36), yaw);
                    b.Words("FOUR DESKS.\nPLENTY FOR ANYBODY", V(1096, 90, -560), Vector3.left, 10, ink);
                    break;
                case 1:
                    foreach (var (x, z) in new[] { (740, -300), (930, -300), (740, -480), (930, -480) }) b.Thing("Copier", V(x, 0, z), new(46, 44, 30), x + z);
                    b.Words("COPIES OF COPIES ROOM", V(960, 120, -130), Vector3.forward, 10, ink);
                    break;
                case 2:
                    for (var k = 0; k < 12; k++) b.Thing("Cabinet", V(736 + 20 * (k % 6) + (k < 6 ? 0 : 80), 0, k < 6 ? -290 : -490), new(20, 54, 28), k < 6 ? 0 : 180);
                    b.Words("PERSONNEL.\nPERSONNEL (FORMER)", V(960, 90, -650), Vector3.back, 10, ink);
                    break;
                case 3:
                    for (var k = 0; k < 9; k++) b.Thing("OfficePlant", V(756 + 80 * (k % 3), 0, -310 - 80 * (k / 3)), new(24, 50, 24), 40 * k);
                    b.Words("MANDATORY OUTDOORS", V(700, 110, -130), Vector3.forward, 10, ink);
                    break;
                default:
                    b.Thing("BoardTable", V(836, 0, -390), new(260, 30, 90));
                    foreach (var x in new[] { 760, 836, 912 }) foreach (var s in new[] { -1, 1 }) b.Thing("OfficeChair", V(x, 0, -390 + s * 70), new(20, 24, 20), s > 0 ? 0 : 180);
                    b.Thing("FlipChart", V(1050, 0, -230), new(38, 70, 20), -120);
                    b.Words("WE'VE ALL BEEN HERE BEFORE", V(700, 100, -650), Vector3.back, 10, ink);
                    break;
            }
        }
    }

    public class Office : Storey
    {
        /// How to tell, each time: what's on the wall on the way in, what's over the three doors, which is lit, and which is right.
        static readonly (string clue, string[] signs, int lit, int right)[] Steps =
        {
            ("FOLLOW THE SIGNS.\nTHAT'S WHAT THEY'RE FOR", new[] { "STAIRS", "MORE OF THIS", "LIFTS" }, -1, 2),
            ("A SIGN THAT'S OFF IS OUT OF DATE", new[] { "LIFTS", "LIFTS", "LIFTS" }, 1, 1),
            ("TODAY IS OPPOSITE DAY.\nIT WAS VOTED FOR", new[] { "NOT THE LIFTS", "LIFTS", "LIFTS" }, -1, 0),
        };

        readonly Dictionary<string, Portal> ways = new();
        readonly List<GameObject>[] signs = new List<GameObject>[Levels.Offices];
        /// Which step each office was last set out for.
        readonly int[] set = new int[Levels.Offices];
        /// Which office you're in, how many you've got right, and the way in's been changed behind you.
        int now, step;
        bool turned;

        public override void Prepare()
        {
            foreach (var portal in GetComponentsInChildren<Portal>(true)) ways[portal.name] = portal;
            for (var i = 0; i < Levels.Offices; i++) signs[i] = new();
            for (var i = 0; i < Levels.Offices; i++)
                for (var k = 0; k < 3; k++)
                {
                    int from = i, which = k;
                    ways[$"Out{i}{k}"].used = () => Arrive(from, which);
                }
            Settle(0);
        }

        public override bool Done
        {
            get
            {
                for (var i = staff.Count - 8; i < staff.Count; i++) if (staff[i].Alive) return false;
                return step == Steps.Length;
            }
        }

        public override void Enter(Vector3 at)
        {
            if (at.z > plan.along + 900)
            {
                step = Steps.Length;
                Wake(Levels.Offices);
                return;
            }
            Settle(0);
        }

        /// Where a door out of here goes, decided before you can see it: on, if it's the right one, and otherwise only somewhere else.
        void Settle(int office)
        {
            set[office] = step;
            foreach (var sign in signs[office]) Destroy(sign);
            signs[office].Clear();
            var (clue, says, lit, right) = Steps[Mathf.Min(step, Steps.Length - 1)];
            Hang(clue, At(Levels.OfficeApart * office, 84, -460), Vector3.back, 8, new(0.12f, 0.16f, 0.14f), office);
            for (var k = 0; k < 3; k++)
            {
                var door = ways[$"Out{office}{k}"];
                var on = k == right && step == Steps.Length - 1 ? Levels.Offices : 1 + (office + k) % (Levels.Offices - 1);
                if (on == office) on = 1 + on % (Levels.Offices - 1);
                door.to = ways["In" + on];
                var shines = lit < 0 || lit == k;
                Hang(says[k], door.transform.position + Vector3.up * 72, door.transform.forward, 13, shines ? new(0.1f, 0.5f, 0.2f) : new(0.4f, 0.42f, 0.4f), office);
                if (lit != k) continue;
                var glow = new GameObject("Glow").AddComponent<Light>();
                glow.transform.position = door.transform.position + Vector3.up * 72 + door.transform.forward * 16;
                (glow.color, glow.range, glow.intensity) = (new(0.3f, 1, 0.45f), 220, Fx.Bright(0.6f));
                glow.transform.SetParent(transform, true);
                signs[office].Add(glow.gameObject);
            }
        }

        void Hang(string words, Vector3 at, Vector3 normal, float high, Color colour, int office)
        {
            var sign = Paint.Sign(words, "Head", colour);
            sign.transform.SetParent(transform, false);
            sign.transform.SetPositionAndRotation(at + normal * 1.4f, Quaternion.LookRotation(-normal));
            sign.transform.localScale = Vector3.one * high;
            signs[office].Add(sign);
        }

        void Arrive(int from, int which)
        {
            var on = int.Parse(ways[$"Out{from}{which}"].to.name[2..]);
            // One you've come back to doesn't count twice.
            if (set[from] == step && step < Steps.Length)
            {
                if (which == Steps[step].right) step++;
                else Hunter.Shout(new[] { "YOU WERE DOING SO WELL", "THIS IS WHY WE HAVE SIGNS", "BACK AGAIN? YOU MUST LIKE IT" }[Random.Range(0, 3)], true);
            }
            // Behind you is where you came from, until you're round the corner.
            var in_ = ways["In" + on];
            in_.to = ways[$"Out{from}{which}"];
            in_.used = () => now = from;
            (now, turned) = (on, false);
            Wake(on);
            if (on < Levels.Offices) Settle(on);
        }

        void Wake(int office)
        {
            foreach (var hunter in staff)
            {
                var far = hunter.Feet.z > plan.along + 900;
                if (far ? office == Levels.Offices : Mathf.RoundToInt((hunter.Feet.x - 800) / Levels.OfficeApart) == office) hunter.Rouse(false);
            }
        }

        public override void Tick(float dt)
        {
            var at = You.State.position;
            if (now == 0 && staff[0].Dormant && at.x > 90) Wake(0);
            if (turned || step == Steps.Length || at.x - Levels.OfficeApart * now < 200) return;
            // It isn't any more.
            turned = true;
            if (now == 0) return;
            var other = 1 + now % (Levels.Offices - 1);
            Settle(other);
            ways["In" + now].to = ways[$"Out{other}0"];
            ways["In" + now].used = () =>
            {
                (now, turned) = (other, true);
                Wake(other);
            };
        }
    }
}
