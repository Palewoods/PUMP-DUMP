using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The ground floor: you walk through the detector, it finds your heart, and everybody shoots all of the marble off.
    public static partial class Levels
    {
        const float GateAt = -130, HallFrom = -376, HallTo = -2700, HallWide = 700, HallHigh = 520, Gallery = 224;
        public static (float x, float z)[] Piers => Rows();

        static (float, float)[] Rows()
        {
            var all = new List<(float, float)>();
            for (var z = -640f; z >= -2140; z -= 300) foreach (var s in new[] { -1, 1 }) all.Add((s * 300, z));
            return all.ToArray();
        }

        static Floor Reception => new()
        {
            name = "1  RECEPTION", words = "", along = 0, end = HallTo - Thick - Tower.Deep, music = "Rooftops", build = BuildReception, kind = typeof(Lobby),
            staff = new (int, Vector3)[]
            {
                // Behind the desk; then out of the side lifts; then along the galleries, with somebody in charge.
                (18, V(-90, 0, -2420)), (18, V(90, 0, -2420)), (18, V(-420, 0, -2100)), (18, V(420, 0, -1900)), (18, V(0, 0, -1750)),
                (18, V(-300, 0, -2790)), (20, V(-250, 0, -2790)), (18, V(300, 0, -2790)), (20, V(250, 0, -2790)), (18, V(-300, 0, -2740)), (18, V(300, 0, -2740)),
                (18, V(-610, Gallery, -900)), (18, V(610, Gallery, -900)), (20, V(-610, Gallery, -1500)), (20, V(610, Gallery, -1500)), (18, V(-610, Gallery, -2000)), (18, V(610, Gallery, -2000)),
            },
            stops = new[] { V(0, 1, HallFrom - 40) }, hearts = new[] { V(-930, 0, -2100) },
            mood = Dim(new(0.1f, 0.09f, 0.08f), new(0.36f, 0.35f, 0.37f), new(1, 0.82f, 0.55f), 7, 1300),
        };

        static void BuildReception(LevelBuilder b)
        {
            var brass = new Color(0.62f, 0.42f, 0.13f);
            var ink = new Color(0.06f, 0.05f, 0.05f);
            // Up from the trains, in the staff lift, and out on the inside of the doors he had shut.
            b.Model("LiftFrame", V(0, 0, 200));
            b.Room(-340, 340, 0, 260, 200, HallFrom + 16, Surface.Marble, Surface.Slabs, Surface.Ceiling, new Way('f', 0, 340, 200));
            foreach (var x in new[] { -110, 0, 110 })
            {
                b.Model("Detector", V(x, 0, GateAt), 180);
                foreach (var s in new[] { -1, 1 }) b.Solid(V(x + s * 29, 0, GateAt + 14), V(x + s * 40, 92, GateAt - 14), true);
                b.Solid(V(x - 40, 88, GateAt + 14), V(x + 40, 102, GateAt - 14), true);
            }
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 160, 0, GateAt + 24), V(s * 340, 44, GateAt - 24), Surface.Veneer, Surface.Marble);
                b.Box(V(s * 45, 0, GateAt + 6), V(s * 65, 90, GateAt - 6), Surface.Veneer, Surface.Marble, false);
                b.Thing("OfficePlant", V(s * 300, 0, 150), new(24, 50, 24));
                b.Thing("Bench", V(s * 300, 0, 0), new(130, 26, 30), -s * 90);
                b.Model("LiftLeaf", V(s * 24, 0, 199), s > 0 ? 180 : 0);
                b.Picture("Door", V(s * 215, 80, 200), Vector3.forward, 84);
                b.Words("SEALED", V(s * 215, 176, 200), Vector3.forward, 14, new Color(0.45f, 0.04f, 0.03f));
            }
            b.Words("PLEASE PLACE ALL METAL, COINS\nAND ORGANS IN THE TRAY", V(0, 226, HallFrom + 16), Vector3.back, 13, ink);
            b.Strip(V(0, 260, 40));
            b.Strip(V(0, 260, -240));

            // The hall.
            b.Room(-HallWide, HallWide, 0, HallHigh, HallFrom, HallTo, Surface.Marble, Surface.Slabs, Surface.Ceiling, new Way('n', 0, 340, 200), new Way('f', 0), new Way('f', -275), new Way('f', 275), new Way('w', -2100, 70, 100));
            // Under the gallery, past the last pier: things handed in at the desk.
            b.Room(-980, -HallWide - Thick * 2, 0, 120, -2010, -2190, Surface.Planks, Surface.Veneer, Surface.Ceiling, new Way('e', -2100, 70, 100));
            b.Words("LOST PROPERTY.\nNOBODY COMES BACK FOR IT", V(-HallWide, 118, -2100), Vector3.right, 9, ink);
            b.Thing("Shelf", V(-848, 0, -2031), new(240, 84, 38), 180);
            b.Thing("Parcel", V(-950, 0, -2150), new(24, 18, 18), 20);
            foreach (var (x, z) in Piers)
            {
                b.Box(V(x - 32, 0, z + 32), V(x + 32, HallHigh, z - 32), Surface.Concrete, Surface.Concrete);
                b.Trim(V(x - 46, 0, z + 46), V(x + 46, 14, z - 46), Surface.Slabs, Surface.Marble);
                b.Trim(V(x - 46, HallHigh - 30, z + 46), V(x + 46, HallHigh, z - 46), Surface.Slabs, Surface.Marble);
            }
            for (var z = -500f; z > HallTo + 100; z -= 420)
            {
                b.Model("Chandelier", V(0, HallHigh, z - 80));
                b.Light(V(0, HallHigh - 190, z - 80));
                foreach (var s in new[] { -1, 1 }) b.Light(V(s * 560, 170, z));
            }
            // Galleries, and the stairs up to them.
            foreach (var s in new[] { -1, 1 })
            {
                b.Box(V(s * 520, Gallery - 18, -760), V(s * HallWide, Gallery, -2200), Surface.Slabs, Surface.Carpet, false);
                b.Box(V(s * 520, Gallery, -760), V(s * 528, Gallery + 34, -2200), Surface.Slabs, Surface.Marble, false);
                b.Trim(V(s * 516, Gallery + 34, -756), V(s * 532, Gallery + 40, -2200), Surface.Veneer, Surface.Veneer);
                for (var z = -780; z >= -2180; z -= 280) b.Box(V(s * 522, 0, z + 10), V(s * 542, Gallery - 18, z - 10), Surface.Slabs, Surface.Slabs);
                for (var k = 0; k < 14; k++) b.Box(V(s * 560, 0, -2648 + 32 * k), V(s * HallWide, 16 * (k + 1), -2200), Surface.Slabs, Surface.Marble, k == 0);
                b.Picture("Door", V(s * HallWide, 55, -560), Vector3.left * s, 58);
                b.Thing("Bench", V(s * 460, 0, -1050), new(130, 26, 30), s * 90);
                b.Thing("Bench", V(s * 460, 0, -1650), new(130, 26, 30), s * 90);
                b.Thing("OfficePlant", V(s * 200, 0, -2640), new(24, 50, 24));
                // The side lifts, full.
                b.Room(s * 275 - 80, s * 275 + 80, 0, 132, HallTo - Thick, HallTo - 170, Surface.Marble, Surface.Veneer, Surface.Ceiling, new Way('n', s * 275));
                b.Light(V(s * 275, 116, HallTo - 90));
                b.Model("LiftFrame", V(s * 275, 0, HallTo), 180);
            }
            b.Model("LiftFrame", V(0, 0, HallTo), 180);
            b.Thing("Reception", V(0, 0, -2340), new(320, 46, 60), 180);
            foreach (var x in new[] { -90, 90 }) b.Thing("OfficeChair", V(x, 0, -2480), new(20, 24, 20), 180);
            b.Model("Directory", V(-440, 90, HallTo + 1), 180);
            b.Words("GOOD MORROW", V(0, 350, HallTo), Vector3.back, 84, brass);
            b.Words("THE FUTURE IS BEHIND US", V(0, 262, HallTo), Vector3.back, 22, ink);
        }
    }

    public class Lobby : Storey
    {
        /// How many of the staff come at a time.
        static readonly int[] Waves = { 5, 6, 6 };
        const float Ringing = 9, Chipped = 46, Tough = 3;

        class Panel
        {
            public Transform at;
            public float left = Tough;
        }
        readonly List<Panel> panels = new();
        LiftDoors[] sides;
        int wave = -1;
        float alarm = -1;
        Light[] lamps;

        bool Over(int which)
        {
            var from = 0;
            for (var i = 0; i < which; i++) from += Waves[i];
            var left = 0;
            for (var i = from; i < from + Waves[which]; i++) if (staff[i].Alive) left++;
            return left <= (which == Waves.Length - 1 ? 0 : 1);
        }
        public override bool Done => wave == Waves.Length - 1 && staff.TrueForAll(h => !h.Alive);

        public override void Prepare()
        {
            sides = new[] { LiftDoors.Put(transform, At(-275, 0, -2708)), LiftDoors.Put(transform, At(275, 0, -2708)) };
            var cube = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
            foreach (var (x, z) in Levels.Piers)
                for (var side = 0; side < 4; side++)
                    for (var y = 0; y < 4; y++)
                    {
                        var turn = Quaternion.Euler(0, 90 * side, 0);
                        var go = new GameObject("Panel", typeof(MeshFilter), typeof(MeshRenderer));
                        go.transform.SetParent(transform, false);
                        go.transform.SetPositionAndRotation(At(x, 72 + 119 * y, z) + turn * Vector3.forward * 36, turn);
                        go.transform.localScale = new(side % 2 == 0 ? 80 : 71, 117, 8);
                        go.GetComponent<MeshFilter>().sharedMesh = cube;
                        go.GetComponent<Renderer>().sharedMaterial = Kit.I.Picture("Marble");
                        panels.Add(new Panel { at = go.transform });
                    }
            Fx.I.struck += Chip;
            lamps = new Light[3];
            for (var i = 0; i < 3; i++)
            {
                lamps[i] = new GameObject("Alarm").AddComponent<Light>();
                lamps[i].transform.SetParent(transform, false);
                lamps[i].transform.position = At(-110 + 110 * i, 112, -130);
                (lamps[i].color, lamps[i].range, lamps[i].intensity) = (new Color(1, 0.25f, 0.05f), 700, 0);
            }
        }

        void OnDestroy()
        {
            if (Fx.I) Fx.I.struck -= Chip;
        }

        /// A bit more of the building comes off.
        void Chip(Vector3 at)
        {
            if (Game.I.Tower != null && Game.I.Tower.Now != this) return;
            for (var i = panels.Count - 1; i >= 0; i--)
            {
                var panel = panels[i];
                var near = panel.at.GetComponent<Renderer>().bounds.ClosestPoint(at);
                if (Vector3.Distance(near, at) > 9) continue;
                if (--panel.left > 0) continue;
                panels.RemoveAt(i);
                Vector3 out_ = panel.at.forward, middle = panel.at.position;
                panel.at.localScale = new(panel.at.localScale.x * 0.42f, 34, 7);
                for (var k = 0; k < 5; k++) Fx.I.Throw(panel.at, middle + out_ * 8 + new Vector3(0, -46 + 23 * k, 0) + Random.insideUnitSphere * 12, out_ * Random.Range(60, 260) + Random.insideUnitSphere * 90 + Vector3.up * Random.Range(20, 180), 9);
                for (var k = 0; k < 3; k++) Fx.I.Smoke(middle + out_ * 10 + Random.insideUnitSphere * 30, 60);
                Sfx.At("Clank", middle, 0.3f);
                Sfx.At("Thud", middle, 0.4f);
                Destroy(panel.at.gameObject);
            }
        }

        public override void Enter(Vector3 at)
        {
            if (at.z > plan.along + 360) Alarm();
        }

        void Alarm()
        {
            alarm = 0;
            wave = 0;
            Send();
        }

        void Send()
        {
            var from = 0;
            for (var i = 0; i < wave; i++) from += Waves[i];
            for (var i = from; i < from + Waves[wave]; i++) staff[i].Rouse(true);
            if (wave == 1)
            {
                foreach (var doors in sides) doors.open = true;
                Sfx.Play("Chime");
                Hunter.Shout("GOING DOWN", true);
            }
            if (wave == 2) Hunter.Shout("MIND THE MARBLE! IT'S ITALIAN!", true);
        }

        public override void Tick(float dt)
        {
            foreach (var doors in sides) doors.Tick(dt);
            Prompt = null;
            var z = You.State.position.z - plan.along;
            if (wave < 0)
            {
                Prompt = z < 100 ? "PLEASE STEP THROUGH THE DETECTOR" : null;
                if (z < 124) return;
                Alarm();
                Hunter.Shout("SIR. SIR. IT SAYS YOU'VE GOT A HEART", true);
            }
            var before = alarm;
            alarm += dt;
            if (alarm < Ringing && (int)(before / 0.75f) != (int)(alarm / 0.75f)) Sfx.At("Chime", At(0, 100, -130), 0.8f, 0);
            foreach (var lamp in lamps) lamp.intensity = alarm < Ringing * 3 ? Fx.Bright(4 * Mathf.Max(0, Mathf.Sin(alarm * 8))) : 0;
            if (wave < Waves.Length - 1 && Over(wave))
            {
                wave++;
                Send();
            }
        }
    }
}
