using System.Linq;
using UnityEngine;

namespace PumpDump
{
    /// What goes on in the forest once you're up: Tom Morrow drives off and the gate shuts after him, the lights go out, and you
    /// go and find a hand for the gate, something to run it, and a car. When you've got the lot they light the bonfire.
    public class Departure : Errand
    {
        /// How near the cars you get before he sees you, and how long he takes: getting in, pulling away, and the gate.
        const float Sees = 1080, GetsIn = 1.3f, Shuts = 2.1f, Rises = 1.1f, Away = 5.6f, Pulls = 560;
        /// How near you have to be to the generator.
        const float Near = 90;
        /// What's kept to say he's gone.
        static readonly Vector3 Gone = new(0, 0, 3560), Door = new(-62, 0, 3566);

        static Vector3 Hand => Woods.Needs[0].at;
        static Vector3 Power => Woods.Needs[1].at;
        static Vector3 Keys => Woods.Needs[2].at;
        static bool Has(Vector3 what) => Game.I.Taken.Contains(what);
        static int Count => Woods.Needs.Count(n => Has(n.at));

        Transform car;
        Actor tom;
        GameObject wall;
        Gate gate;
        Light fire;
        /// Seconds since he saw you, and since they lit it; under 0 until then.
        float leaving = -1, burning = -1;
        int had;
        bool up, begun;

        public override bool Out => Has(Keys) && Has(Woods.Needs[0].gate);
        public override string Done => Game.I.Level.done;
        protected override Clue[] Clues => Woods.Clues;

        public override (string what, string how) Aim
        {
            get
            {
                if (!Has(Gone)) return ("TOM MORROW HAD YOU KILLED. HE'S LEAVING", "THE CAR PARK'S STRAIGHT AHEAD. GET AFTER HIM");
                if (Count == Woods.Needs.Length) return ("SHOW THE GATE ITS HAND", "THEN FIND THE OCHRE ONE");
                var left = new[] { (Hand, "A HAND: THE CAMP, WEST"), (Power, "POWER: THE QUARRY, SOUTH"), (Keys, "KEYS: THE RETREAT, EAST") };
                return ("GET THE GATE OPEN, AND GET A CAR", string.Join("  -  ", left.Where(l => !Has(l.Item1)).Select(l => l.Item2)));
            }
        }

        /// After him; then whatever's nearest that you haven't got; then the gate, and the car.
        public override Vector3? Goal
        {
            get
            {
                if (Out) return Game.I.Level.exit;
                if (!Has(Gone)) return new Vector3(0, 0, 3000);
                var from = Game.I.Player.State.position;
                return Count == Woods.Needs.Length ? new Vector3(0, 0, 3280) : Woods.Needs.Select(n => n.at).Where(at => !Has(at)).OrderBy(at => Vector3.Distance(from, at)).First();
            }
        }

        public static Errand Begin(Transform parent)
        {
            var it = new GameObject("Departure").AddComponent<Departure>();
            it.transform.SetParent(parent, false);
            var game = Game.I;
            it.gate = game.Shut;
            it.had = Count;
            it.ToldAt = game.Clock;
            if (!Has(Gone)) it.Wait();
            if (it.had == Woods.Needs.Length) it.Burn();
            else for (var i = Woods.Last.from; i < Woods.Last.to; i++) game.Crowd[i].Sleep();
            return it;
        }

        /// His car's outside already with the engine running, and he's stood by it being thanked.
        void Wait()
        {
            car = new GameObject("His").transform;
            car.SetParent(transform, false);
            car.position = Gone;
            Instantiate(Kit.I.Prop("CarTom"), car);
            foreach (var s in new[] { -1, 1 })
            {
                var tail = new GameObject("Tail").AddComponent<Light>();
                tail.transform.SetParent(car, false);
                tail.transform.localPosition = new(s * 30, 34, -112);
                (tail.color, tail.range, tail.intensity) = (new(1, 0.12f, 0.06f), 240, Fx.Bright(0.8f));
            }
            var beam = new GameObject("Beam").AddComponent<Light>();
            beam.transform.SetParent(car, false);
            beam.transform.SetLocalPositionAndRotation(new(0, 40, 100), Quaternion.Euler(6, 0, 0));
            (beam.type, beam.spotAngle, beam.color, beam.range, beam.intensity) = (LightType.Spot, 70, new(1, 0.9f, 0.7f), 1500, Fx.Bright(6));
            tom = Instantiate(Kit.I.morrow, Door + Vector3.left * 46, Quaternion.Euler(0, 180, 0), transform).AddComponent<Actor>();
            gate.Up = 0;
            // For as long as the way's clear he's the only one it's clear for.
            wall = new GameObject("Wall") { layer = World.Layer };
            wall.transform.SetParent(transform, false);
            wall.transform.position = gate.plan.gate + Vector3.up * 300;
            wall.AddComponent<BoxCollider>().size = new(gate.plan.wide, 600, 12);
        }

        void Leave(float dt)
        {
            var game = Game.I;
            if (leaving < 0)
            {
                if (Vector3.Distance(game.Player.State.position, Gone) > Sees) return;
                Hunter.Shout("LESTER! YOU LOOK WELL. I REALLY CAN'T STOP", true);
            }
            var was = leaving;
            leaving = Mathf.Max(leaving, 0) + dt;
            bool Passed(float at) => was < at && leaving >= at;
            if (tom)
            {
                tom.transform.position = Vector3.MoveTowards(tom.transform.position, Door, 62 * dt);
                tom.transform.rotation = Quaternion.RotateTowards(tom.transform.rotation, Quaternion.Euler(0, 90, 0), 240 * dt);
                tom.speed = 60;
                if (Passed(GetsIn))
                {
                    Destroy(tom.gameObject);
                    Sfx.At("Thud", Door + Vector3.up * 40);
                }
            }
            if (Passed(GetsIn + 0.3f)) Sfx.At("SawStart", Gone + Vector3.up * 30, 0.6f);
            var gone = Mathf.Max(0, leaving - GetsIn - 0.3f);
            if (car)
            {
                // Down on its back springs as it goes.
                car.SetPositionAndRotation(Gone + Vector3.forward * (Pulls * gone * gone / 2), Quaternion.Euler(-2.2f * Mathf.Clamp01(gone * 2), 0, 0));
                if (gone > 0 && gone < 1.5f && Random.value < 0.5f) Fx.I.Smoke(car.position + new Vector3(Random.Range(-34, 34), 10, -96), 22);
                if (car.position.z > 5900) Destroy(car.gameObject);
            }
            if (Passed(Shuts)) Sfx.At("Groan", gate.plan.gate + Vector3.up * 50);
            if (leaving >= Shuts && !up)
            {
                var share = Mathf.Clamp01((leaving - Shuts) / Rises);
                gate.Up = share;
                up = share == 1;
                if (up) Destroy(wall);
            }
            if (Passed(3.6f)) Tell("MR. MORROW HAS LEFT THE RETREAT. THE GATE IS NOW SHUT. PLEASE ENJOY THE BONF");
            if (leaving < Away) return;
            Sfx.Play("Clank", 0.8f);
            game.Taken.Add(Gone);
            ToldAt = game.Clock;
        }

        static void Tell(string words)
        {
            Sfx.Play("Tannoy");
            Hunter.Shout(words, true);
        }

        public override void Tick(float dt)
        {
            var game = Game.I;
            if (!begun)
            {
                // Once you're on your feet: the one thing you've been left.
                (begun, ToldAt) = (true, game.Clock);
                if (!Has(Gone) && !Known(Woods.Receipt)) Hold(Woods.Receipt, 6);
            }
            base.Tick(dt);
            if (!Has(Gone)) Leave(dt);
            var to = game.Player.State.position - Power;
            if (!Has(Power) && Movement.Flat(to).magnitude < Near && Mathf.Abs(to.y) < 60)
            {
                game.Taken.Add(Power);
                Sfx.At("SawStart", Power + Vector3.up * 30);
                game.Player.Shake(0.3f);
                for (var i = 0; i < 6; i++) Fx.I.Smoke(Power + new Vector3(Random.Range(-40, 40), 60, -60), 26);
                Tell("FIRE. THANK YOU. AND THE COFFEE'S BACK ON");
                game.Got(Woods.Needs[1]);
            }
            if (Count != had)
            {
                had = Count;
                ToldAt = game.Clock;
                if (had == Woods.Needs.Length && burning < 0) Burn();
            }
            if (burning < 0) return;
            var then = burning;
            burning += dt;
            if (then < 3 && burning >= 3) Tell("THE BONFIRE HAS BEEN BROUGHT FORWARD. PLEASE STAND BACK FROM MR. MORROW");
            if (then < 11 && burning >= 11) Tell("SOMEBODY'S LEAVING EARLY. CAR PARK, EVERYBODY");
            fire.intensity = Fx.Bright(9 + 2 * Mathf.PerlinNoise1D(Time.time * 5));
            for (var i = 0; i < 3; i++)
            {
                var high = Random.value;
                Fx.I.Fire(Woods.Man + new Vector3(Random.Range(-1f, 1f) * (high < 0.4f ? 80 : 125), 30 + 540 * high, Random.Range(-60, 60)), Random.Range(170, 330) * (1.1f - 0.5f * high), Random.Range(0.6f, 1.1f));
            }
            if (Random.value < 0.1f) Fx.I.Smoke(Woods.Man + new Vector3(Random.Range(-90, 90), 640, 0), 240);
        }

        /// Everybody who missed their targets goes up with him, and everybody who didn't comes to see where you've got to.
        void Burn()
        {
            burning = 0;
            fire = new GameObject("Bonfire").AddComponent<Light>();
            fire.transform.SetParent(transform, false);
            fire.transform.position = Woods.Man + new Vector3(0, 330, -150);
            (fire.color, fire.range) = (new(1, 0.45f, 0.16f), 3000);
            for (var i = Woods.Last.from; i < Woods.Last.to; i++) if (Game.I.Crowd[i].Dormant) Game.I.Crowd[i].Rouse(false);
            Game.Dress(Woods.Bonfire);
        }

        public override void Skip(int to)
        {
            var game = Game.I;
            if (car) Destroy(car.gameObject);
            if (tom) Destroy(tom.gameObject);
            if (wall) Destroy(wall);
            gate.Up = 1;
            game.Taken.Add(Gone);
            game.Taken.Add(Hand);
            game.Taken.Add(Power);
            if (to > 0) game.Taken.Add(Keys);
        }
    }
}
