using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Morrow's Tower, floor by floor. Each is built on its own a long way from the rest: see Tower for how you get between them.
    public static partial class Levels
    {
        public static Floor[] Floors => floors ??= new[] { Reception, TheOffice, HumanResources, Canteen, Meetings, Accounting, Penthouse };
        static Floor[] floors;

        static Level MorrowsTower()
        {
            var (at, looks, stops, hearts, secrets) = (new List<Vector3>(), new List<int>(), new List<Vector3>(), new List<Vector3>(), new List<(string, Vector3)>());
            foreach (var floor in Floors)
            {
                var up = Vector3.forward * floor.along;
                foreach (var (look, feet) in floor.staff)
                {
                    at.Add(feet + up);
                    looks.Add(look);
                }
                if (floor != Floors[0]) stops.Add(V(0, 1, 64) + up);
                foreach (var stop in floor.stops) stops.Add(stop + up);
                foreach (var heart in floor.hearts) hearts.Add(heart + up);
                foreach (var (odd, feet) in floor.secrets) secrets.Add((odd, feet + up));
            }
            return new Level
            {
                name = "MORROW'S TOWER", air = "Hall", toll = "POSITIONS TERMINATED", blurb = "Seven floors, and Tom Morrow's on the last. Every department has its own way of doing things. The lift works. That's the good news.",
                spawn = V(0, 1, 60), exit = null, tower = true, done = "END OF DEMO",
                hunters = at.ToArray(), looks = looks.ToArray(), stops = stops.ToArray(), hearts = hearts.ToArray(), secrets = secrets.ToArray(), mood = Floors[0].mood, build = BuildTower,
            };
        }

        static void BuildTower(LevelBuilder b)
        {
            foreach (var floor in Floors)
            {
                var part = b.Part(floor.name);
                (part.along, part.mood) = (floor.along, floor.mood);
                floor.build(part);
                if (floor != Floors[0]) Lift(part, 0);
                if (floor != Floors[^1]) Lift(part, floor.end);
            }
        }

        /// The inside of a lift, its middle at `z`.
        static void Lift(LevelBuilder b, float z)
        {
            const float High = 132, Half = Tower.Wide, Deep = Tower.Deep;
            b.Box(V(-Half - Thick, -Thick, z + Deep + Thick), V(Half + Thick, 0, z - Deep - Thick), Surface.Plates, Surface.Marble, false);
            b.Box(V(-Half - Thick, High, z + Deep), V(Half + Thick, High + Thick, z - Deep), Surface.Plates, Surface.Plates, false);
            foreach (var s in new[] { -1, 1 }) b.Solid(V(s * Half, 0, z + Deep), V(s * (Half + Thick), High, z - Deep));
            foreach (var s in new[] { -1, 1 })
            {
                foreach (var e in new[] { -1, 1 }) b.Solid(V(s * 48, 0, z + e * Deep), V(s * (Half + Thick), High, z + e * (Deep - 5)));
                b.Solid(V(-48, 114, z + s * Deep), V(48, High, z + s * (Deep - 5)));
            }
            // Nothing's built behind the ones you arrive in.
            if (z == 0) b.Box(V(-Half - Thick, 0, z + Deep + Thick), V(Half + Thick, High, z + Deep + 2), Surface.Plates, Surface.Plates, false);
            b.Model("LiftCab", V(0, 0, z));
            b.Light(V(0, 112, z));
        }

        /// Indoors: no sun, one colour of light, and a dark at the end of it.
        static Mood Dim(Color fog, Color sky, Color lamp, float power = 6, float range = 1100) => new()
        {
            fog = fog, top = fog * 0.4f, cloud = fog, sun = Color.black, sunPower = 0, sunWay = Vector3.down, sky = sky, ground = sky * 0.7f, lamp = lamp, lampPower = power, lampRange = range, hands = Color.Lerp(lamp, Color.white, 0.6f),
        };
    }
}
