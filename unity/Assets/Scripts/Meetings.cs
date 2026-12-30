using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Meetings: time stands still in them. It only goes on when you do.
    public static partial class Levels
    {
        /// Where each of the rooms starts and ends.
        public static (float from, float to)[] Rooms => new (float, float)[] { (-560, -1160), (-1560, -2320), (-2720, -3560) };

        static Floor Meetings => new()
        {
            name = "5  MEETINGS", words = "FIFTH FLOOR. MEETINGS. PEOPLE SAY TIME STANDS STILL IN THERE. WE BILL FOR IT ANYWAY",
            along = 22000, end = Rooms[2].to - Thick - Tower.Deep, kind = typeof(Meeting), build = BuildMeetings, music = "Rooftops",
            staff = new (int, Vector3)[]
            {
                (19, V(-180, 0, -980)), (20, V(180, 0, -1080)), (19, V(0, 0, -1100)),
                (20, V(-300, 0, -1900)), (19, V(300, 0, -1900)), (19, V(-120, 0, -2240)), (19, V(120, 0, -2240)), (18, V(0, 0, -2020)),
                (18, V(-380, 0, -3000)), (18, V(380, 0, -3000)), (20, V(-200, 0, -3480)), (20, V(200, 0, -3480)), (19, V(0, 0, -3375)), (19, V(-400, 0, -3400)), (19, V(400, 0, -3400)),
            },
            stops = new[] { V(0, 1, -480), V(0, 1, -1480), V(0, 1, -2640) },
            mood = Dim(new(0.26f, 0.27f, 0.3f), new(0.42f, 0.43f, 0.47f), new(1, 0.93f, 0.8f), 4.5f, 950),
        };

        static void BuildMeetings(LevelBuilder b)
        {
            var ink = new Color(0.06f, 0.06f, 0.07f);
            var red = new Color(0.55f, 0.06f, 0.05f);
            for (var i = 0; i < 3; i++)
            {
                var (from, to) = Rooms[i];
                var start = i == 0 ? -Tower.Deep - Thick : Rooms[i - 1].to - Thick;
                b.Room(-80, 80, 0, 130, start, from + 16, Surface.Carpet, Surface.Veneer, Surface.Ceiling, new Way('n', 0), new Way('f', 0));
                b.Strip(V(0, 130, start - 100));
                b.Strip(V(0, 130, from + 110));
                var wide = 300 + 90 * i;
                b.Room(-wide, wide, 0, 190, from, to, Surface.Carpet, Surface.Wall, Surface.Ceiling, new Way('n', 0), new Way('f', 0));
                for (var z = from - 140; z > to + 60; z -= 260) foreach (var s in new[] { -1, 1 }) b.Strip(V(s * wide * 0.5f, 190, z));
                foreach (var s in new[] { -1, 1 })
                {
                    b.Trim(V(s * wide, 0, from), V(s * (wide - 3), 56, to), Surface.Veneer, Surface.Veneer);
                    b.Thing("OfficePlant", V(s * (wide - 26), 0, from - 30), new(24, 50, 24));
                }
                b.Model("WallClock", V(0, 145, to + 1), 180, 0.55f);
            }
            b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick));
            b.Model("LiftFrame", V(0, 0, Rooms[2].to), 180);
            b.Words("NOTHING HAPPENS IN HERE\nUNLESS YOU DO SOMETHING", V(-80, 86, -300), Vector3.right, 9, ink);
            b.Words("1", V(0, 128, Rooms[0].from + 16), Vector3.back, 12, ink);

            // One table. A bigger one, and a wall of screens. Then the board.
            b.Thing("BoardTable", V(0, 0, -860), new(260, 30, 90));
            Seats(b, 0, -860);
            b.Thing("FlipChart", V(-230, 0, -1090), new(38, 70, 20), 150);
            foreach (var x in new[] { -210, 210 }) b.Thing("Partition", V(x, 0, -900), new(72, 60, 5));
            b.Words("AGENDA:\n1. YOU\n2. ANY OTHER BUSINESS", V(300, 110, -860), Vector3.left, 14, ink);

            foreach (var x in new[] { -170, 170 }) { b.Thing("BoardTable", V(x, 0, -1840), new(260, 30, 90), 90); Seats(b, x, -1840, 90); }
            foreach (var x in new[] { -290, -110, 110, 290 }) b.Thing("Partition", V(x, 0, -2110), new(72, 60, 5));
            foreach (var x in new[] { -200, 200 }) b.Box(V(x - 26, 0, -1640), V(x + 26, 190, -1692), Surface.Veneer, Surface.Veneer);
            b.Words("THIS MEETING COULD\nHAVE BEEN A MURDER", V(-390, 115, -1950), Vector3.right, 16, red);

            b.Thing("BoardTable", V(0, 0, -2990), new(260, 30, 90), 90);
            b.Thing("BoardTable", V(0, 0, -3190), new(260, 30, 90), 90);
            foreach (var x in new[] { -260, 260 })
                foreach (var z in new[] { -2920, -3260 }) b.Box(V(x - 30, 0, z + 30), V(x + 30, 190, z - 30), Surface.Veneer, Surface.Veneer);
            foreach (var x in new[] { -330, 330 }) for (var k = 0; k < 4; k++) b.Thing("Cabinet", V(x + 21 * k - 30, 0, -3110), new(20, 54, 28));
            foreach (var x in new[] { -140, 140 }) b.Thing("Partition", V(x, 0, -3400), new(72, 60, 5));
            b.Words("THE BOARD", V(-200, 150, Rooms[2].to), Vector3.back, 20, red);
            b.Words("IS SITTING", V(200, 150, Rooms[2].to), Vector3.back, 20, red);
        }

        static void Seats(LevelBuilder b, float x, float z, float yaw = 0)
        {
            foreach (var u in new[] { -80, 0, 80 })
                foreach (var s in new[] { -1, 1 }) b.Thing("OfficeChair", V(x, 0, z) + Quaternion.Euler(0, yaw, 0) * new Vector3(u, 0, s * 72), new(20, 24, 20), yaw + (s > 0 ? 180 : 0));
        }
    }

    public class Meeting : Storey
    {
        /// How fast time goes when you're stood still, and how long pulling a trigger lets it run for.
        const float Still = 0.045f, Trigger = 0.16f;
        const float Step = 1f / 60;

        int room = -1;
        float pace = 1, let;

        readonly List<Hunter>[] rooms = { new(), new(), new() };
        List<Hunter> In(int which) => rooms[which];
        bool Sitting => room >= 0 && In(room).Exists(h => h.Alive);

        public override void Prepare()
        {
            foreach (var hunter in staff) rooms[System.Array.FindIndex(Levels.Rooms, r => hunter.Feet.z - plan.along < -r.to)].Add(hunter);
        }

        public override void Enter(Vector3 at)
        {
            room = -1;
            for (var i = 0; i < 3; i++) if (at.z - plan.along > -Levels.Rooms[i].to) room = i;
        }
        public override bool Done => room == 2 && !Sitting;

        public override void Tick(float dt)
        {
            var z = You.State.position.z - plan.along;
            for (var i = room + 1; i < 3; i++)
                if (z > -Levels.Rooms[i].from - 60)
                {
                    room = i;
                    foreach (var hunter in In(i)) hunter.Rouse(true);
                    Sfx.Play("Tannoy", 0.5f);
                }
            Prompt = Sitting ? pace < 0.3f ? "TIME IS WAITING FOR YOU" : null : room == 2 ? null : z < 400 ? "MEETINGS IN PROGRESS. TIME ONLY PASSES IF YOU DO" : null;
        }

        void Update()
        {
            var game = Game.I;
            if (!game.Playing) return;
            var dt = Time.unscaledDeltaTime;
            var go = 1f;
            if (Sitting)
            {
                if (GameInput.Held(Act.Fire) || GameInput.Held(Act.Jump) || GameInput.Held(Act.Dash) || GameInput.Held(Act.Slide) || GameInput.Held(Act.Hang)) let = Trigger;
                let -= dt;
                // In the air you're on your way whether you like it or not, but not in any hurry.
                go = Mathf.Max(GameInput.Move().magnitude, let > 0 ? 0.8f : 0, You.State.onGround ? Still : 0.3f, You.State.dash != null ? 1 : 0, game.Heart.sinceSqueeze < 0.2f ? 0.5f : 0);
            }
            pace = Mathf.MoveTowards(pace, go, dt * (go > pace ? 9 : 5));
            Time.timeScale = pace;
            Time.fixedDeltaTime = Step * Mathf.Max(pace, 0.02f);
        }

        void OnDisable()
        {
            if (Time.timeScale > 0) Time.timeScale = 1;
            (Time.fixedDeltaTime, pace) = (Step, 1);
        }
    }
}
