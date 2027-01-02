using UnityEngine;

namespace PumpDump
{
    /// How you come to be in hospital, out of your own eyes: out of what's left of next door on one good leg, as far as you
    /// get; picked up; wheeled in; and woken by somebody very kind, who'd only like your heart. You take hold of it too.
    public class Admission : MonoBehaviour
    {
        public enum Part { Limp, Found, Carried, Ward, Theatre, Rise }

        /// How long each of them lasts. The theatre's over when you've won.
        static readonly float[] Lasts = { 15.2f, 10.5f, 8, 15.5f, float.PositiveInfinity, 1.7f };
        /// One step and one drag of the other, how far that gets you, when you stop for breath, and when you go down.
        const float Step = 1.3f, Stride = 47, Falls = 11.6f;
        static readonly Vector2 Breath = new(5.3f, 7.5f);
        /// When he's got his hand in, how long it takes him to get it out, and how many pulls it takes you to get it back.
        const float Cuts = 5.4f, Draws = 1.5f;
        const int Pulls = 7;
        /// How far round each finger's come from holding a bar: hanging loose, and flat on something.
        const float Loose = 0.76f, Flat_ = 0.98f;
        /// From his wrist to the middle of what he's got hold of, as he was modelled.
        static readonly Vector3 Grab = new(0.6f, -4.6f, 5.2f);
        /// How far up out of you he has it.
        const float High = 7.5f;

        static readonly (Part part, float at, string words)[] Script =
        {
            (Part.Found, 2.9f, "THERE'S ONE HERE"), (Part.Found, 4.5f, "IS HE ALIVE?"), (Part.Found, 6.1f, "NO. BRING HIM ANYWAY"), (Part.Found, 8.2f, "EASY NOW, LOVE. WE'VE GOT YOU"),
            (Part.Carried, 0.8f, "PULSE?"), (Part.Carried, 2.3f, "ON AND OFF"), (Part.Carried, 4.3f, "HE'S COLD"), (Part.Carried, 5.7f, "HE CAME LIKE THAT"),
            (Part.Ward, 1.4f, "GOOD MORNING, MR. DAY. YOU'VE HAD A FALL"), (Part.Ward, 4.4f, "YOU'RE QUITE SAFE. WE'VE PUT BACK EVERYTHING WE RECOGNISED"), (Part.Ward, 8, "THE FLOWERS ARE FROM MR. MORROW"),
            (Part.Ward, 10.6f, "HE ONLY ASKS FOR ONE THING. IT'S ABOUT THE SIZE OF A FIST"), (Part.Ward, 13.4f, "COUNT BACK FROM TEN FOR ME"),
            (Part.Theatre, 1, "TOM WANTS IT BY NOON, AND HE WANTS IT BEATING"), (Part.Theatre, 3.4f, "WON'T HE NEED IT?"), (Part.Theatre, 4.6f, "HE'S NEVER SAID SO"), (Part.Theatre, 7.3f, "THERE WE ARE. WHO'S GOT THE BOX?"),
            (Part.Theatre, 12, "MR. DAY, THAT'S HOSPITAL PROPERTY"), (Part.Rise, 0.15f, "HE'S... SOMEBODY DISCHARGE HIM!"),
        };

        static readonly Mood Night = new()
        {
            fog = new(0.075f, 0.085f, 0.12f), top = new(0.015f, 0.02f, 0.05f), cloud = new(0.12f, 0.12f, 0.16f), sun = new(0.5f, 0.62f, 0.95f), sunPower = 0.85f, sunWay = LevelBuilder.V(0.45f, -0.75f, -0.35f),
            sky = new(0.13f, 0.15f, 0.22f), ground = new(0.06f, 0.05f, 0.05f), lamp = new(1, 0.6f, 0.3f), near = 120, far = 1500, stars = 0.6f, hands = new(0.9f, 0.95f, 1), wet = 0.2f,
        };

        public Part Now { get; private set; }
        Hospital to;
        float time, walked, step, tugged = 9, gripped = -1, held;
        int pulls;
        Rig you, his;
        Transform next, van, trolley, heart, doctor, taker, sister, surgeon;
        Actor doctors, takers, sisters;
        /// Where his hand is, and which way he's reaching.
        Vector3 taking;
        Quaternion takes = Quaternion.identity;
        /// Your eyes, the middle of your shoulders and your two hands, each with some weight to it.
        Pull at;
        readonly Pull[] hands = new Pull[2];
        Swing looking;
        bool fresh = true;
        readonly Transform[] fires = new Transform[3];

        static readonly Vector3 From = Infirmary.Ruin + new Vector3(0, 0, 20);

        public static Admission Begin(Hospital hospital)
        {
            var it = new GameObject("Admission").AddComponent<Admission>();
            it.transform.SetParent(hospital.transform, false);
            it.to = hospital;
            it.next = hospital.transform.parent.Find("NextDoor");
            it.you = new Rig(it.Put("Dangling"));
            it.van = it.Put("Ambulance");
            it.trolley = it.Put("Gurney");
            (it.doctor, it.doctors) = it.Somebody(Kit.I.Prop("Seymour"));
            (it.taker, it.takers) = it.Somebody(Kit.I.Prop("SeymourTakes")); // him again, with an arm that bends
            it.his = new Rig(it.taker.GetChild(0));
            (it.sister, it.sisters) = it.Somebody(Kit.I.Prop("SisterPush"));
            (it.surgeon, _) = it.Somebody(Kit.I.hunters[25]);
            it.heart = it.Put("FoundHeart");
            for (var i = 0; i < 3; i++)
            {
                it.fires[i] = new GameObject("Fire").transform;
                it.fires[i].SetParent(it.transform, false);
                it.fires[i].position = From + new Vector3(new[] { -72, 96, -110 }[i], 6, new[] { 84, 350, 560 }[i]);
                var glow = it.fires[i].gameObject.AddComponent<Light>();
                (glow.color, glow.range) = (new(1, 0.5f, 0.18f), 420);
            }
            foreach (var s in new[] { -1, 1 })
            {
                // Two lamps on the front of it, and what they do to your eyes.
                var lamp = new GameObject("Lamp").AddComponent<Light>();
                lamp.transform.SetParent(it.van, false);
                lamp.transform.position = it.van.position + new Vector3(s * 26, 30, 104);
                (lamp.type, lamp.color, lamp.range, lamp.spotAngle, lamp.intensity) = (LightType.Spot, new(1, 0.95f, 0.8f), 1100, 70, Fx.Bright(5));
                Halo.Put(lamp.transform.position, new Color(1, 0.94f, 0.75f) * 0.8f, 110).transform.SetParent(it.van, true);
            }
            it.Go(Part.Limp);
            return it;
        }

        Transform Put(string name)
        {
            var holder = new GameObject(name).transform;
            holder.SetParent(transform, false);
            Instantiate(Kit.I.Prop(name), holder);
            return name == "Dangling" ? holder.GetChild(0) : holder;
        }

        (Transform, Actor) Somebody(GameObject model)
        {
            var holder = new GameObject(model.name).transform;
            holder.SetParent(transform, false);
            var body = Instantiate(model, holder).AddComponent<Actor>();
            (body.crouch, body.spread) = (0.15f, 1);
            return (holder, body);
        }

        public void Go(Part part)
        {
            (Now, time, fresh) = (part, 0, true);
            Hunter.said = null;
            if (part == Part.Limp) Game.Dress(Night);
            if (part == Part.Carried) Game.Dress(Game.I.Level.mood);
            foreach (var fire in fires) fire.gameObject.SetActive(part <= Part.Found);
            van.gameObject.SetActive(part == Part.Found);
            trolley.gameObject.SetActive(part is Part.Found or Part.Carried);
            doctor.gameObject.SetActive(part is Part.Found or Part.Carried or Part.Ward);
            taker.gameObject.SetActive(part >= Part.Theatre);
            sister.gameObject.SetActive(part is Part.Found or Part.Carried);
            surgeon.gameObject.SetActive(part == Part.Theatre);
            heart.gameObject.SetActive(false);
            doctors.speed = sisters.speed = 0;
            if (part != Part.Rise) return;
            heart.gameObject.SetActive(true);
            Sfx.Play("Rip");
            Sfx.Play("Thud");
        }

        /// What you do about it, in step with the game.
        public void Tick(float dt)
        {
            if (GameInput.Pressed(Act.Jump))
            {
                End();
                return;
            }
            if (Now != Part.Theatre || time < Cuts + Draws || !GameInput.Pressed(Act.Fire) || (gripped >= 0 && (gripped < 0.3f || tugged < 0.12f))) return;
            if (gripped < 0)
            {
                gripped = 0;
                Sfx.Play("Squelch", 0.8f);
                return;
            }
            pulls++;
            tugged = 0;
            var game = Game.I;
            var last = pulls >= Pulls;
            game.Health.flash = last ? 0.9f : 0.35f;
            game.Player.Shake(last ? 1 : 0.4f);
            game.Player.Kick(last ? 1.4f : 0.45f);
            Sfx.Play("Squelch", 0.7f);
            if (pulls % 2 == 1) Sfx.Play("Heave");
            Fx.I.Blood(heart.position + Vector3.forward * 4, Vector3.forward * 1.5f, last ? 24 : 8, 0.3f);
            if (last) Go(Part.Rise);
        }

        public void End()
        {
            if (next) next.gameObject.SetActive(false);
            gameObject.SetActive(false);
            Destroy(gameObject);
            Game.I.Health.flash = 0;
            to.Woken();
        }

        static float Ease(float from, float upTo, float t) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, upTo, t));
        /// Up and down again over this long, 0 to 1 to 0.
        static float Hump(float t, float over) => t > 0 && t < over ? Mathf.Sin(Mathf.PI * t / over) : 0;

        void Update()
        {
            var game = Game.I;
            if (!game.Playing) return;
            var dt = Mathf.Min(Time.deltaTime, 0.05f);
            var was = time;
            time += dt;
            tugged += dt;
            if (gripped >= 0) gripped += dt;
            bool Passed(float when) => was < when && time >= when;
            foreach (var (part, when, words) in Script)
                if (part == Now && Passed(when) && !(when == 12 && gripped >= 0)) Hunter.Shout(words, true);
            switch (Now)
            {
                case Part.Limp: Limp(dt, Passed); break;
                case Part.Found: Lie(dt, Passed); break;
                case Part.Carried: Carried(dt, Passed); break;
                case Part.Ward: Ward(dt); break;
                case Part.Theatre: Theatre(dt, Passed); break;
                case Part.Rise: Rise(dt); break;
            }
            fresh = false;
            if (Now <= Part.Found)
                for (var i = 0; i < 3; i++)
                {
                    fires[i].GetComponent<Light>().intensity = Fx.Bright(1.5f + 0.8f * Mathf.PerlinNoise(Time.time * 7, i * 5));
                    if (Random.value < dt * 26) Fx.I.Fire(fires[i].position + new Vector3(Random.Range(-16f, 16f), 0, Random.Range(-12f, 12f)), Random.Range(12f, 26f), 0.5f);
                    if (Random.value < dt * 3) Fx.I.Smoke(fires[i].position + Vector3.up * Random.Range(30f, 90f), 34);
                }
            game.Dark = Shut;
            if (time < Lasts[(int)Now]) return;
            if (Now == Part.Rise) End();
            else Go(Now + 1);
        }

        /// Everything you've got goes where it's pulled: your shoulders, your eyes, and your hands at the ends of your arms.
        void Move(float dt, Vector3 shoulders, Quaternion turn, Quaternion look, float quick, float stiff, Vector3 legs, (Vector3 at, Quaternion turn, float open) left, (Vector3 at, Quaternion turn, float open) right, float swift = 9)
        {
            if (fresh)
            {
                (at.at, at.going, looking.at, looking.going) = (shoulders, Vector3.zero, look, Vector3.zero);
                (hands[0].at, hands[1].at, hands[0].going, hands[1].going) = (left.at - shoulders, right.at - shoulders, Vector3.zero, Vector3.zero);
            }
            at.To(shoulders, quick, stiff, dt);
            looking.To(look, 7, 0.75f, dt);
            Getaway.Pose(you, at.at, turn, legs, 0.15f, Time.time);
            for (var i = 0; i < 2; i++)
            {
                var hand = i == 0 ? left : right;
                hands[i].To(hand.at - shoulders, swift, 0.62f, dt);
                // No two fingers the same, and none of them quite still.
                Getaway.Arm(you, i, at.at + hands[i].at, turn * new Vector3(i == 0 ? -0.8f : 0.8f, -1, -0.35f), hand.turn, f => hand.open * (0.97f + 0.05f * Mathf.Sin(2.4f * f + 1.7f * i + Time.time * 1.3f)) - (hand.open > 0.5f ? 0.035f * f : 0));
            }
            to.Look(at.at + turn * Eyes, looking.at);
        }

        /// Where your eyes are from the middle of your shoulders.
        static readonly Vector3 Eyes = new(0, 9, 5.2f);

        static (Vector3 at, Quaternion turn, float open) Mix((Vector3 at, Quaternion turn, float open) a, (Vector3 at, Quaternion turn, float open) b, float t) =>
            (Vector3.Lerp(a.at, b.at, t), Quaternion.Slerp(a.turn, b.turn, t), Mathf.Lerp(a.open, b.open, t));

        /// On your side, your top hand lying where it fell, in front of your face.
        static (Vector3, Quaternion, float) Dropped(Vector3 shoulders) => (new(shoulders.x - 5, 1.9f, shoulders.z + 14), Palm(Vector3.down, new Vector3(-0.5f, 0, 1)), Loose);

        /// Somebody's legs go as fast as they do.
        static void Walk(Transform who, Actor body, Vector3 to, float yaw, float dt)
        {
            body.speed = dt > 0 ? Mathf.Lerp(body.speed, (to - who.position).magnitude / dt, 1 - Mathf.Exp(-12 * dt)) : 0;
            who.SetPositionAndRotation(to, Quaternion.Euler(0, yaw, 0));
        }

        /// A palm facing that way, with its fingers that way.
        static Quaternion Palm(Vector3 facing, Vector3 fingers) => Quaternion.LookRotation(facing, fingers);

        void Limp(float dt, System.Func<float, bool> passed)
        {
            // One good leg and one to bring along after it.
            var going = time < 1.2f ? 0 : 1 - Ease(Breath.x - 0.5f, Breath.x, time) * (1 - Ease(Breath.y, Breath.y + 0.5f, time));
            if (time > Falls) going = 0;
            var then = step;
            step += going * dt / Step;
            var f = Mathf.Repeat(step, 1);
            if (Mathf.Floor(then) != Mathf.Floor(step)) Sfx.Play("Step", 0.7f);
            if (Mathf.Repeat(then, 1) < 0.55f && f >= 0.55f) Sfx.Play("Thud", 0.25f);
            if (Mathf.Floor(then / 3) != Mathf.Floor(step / 3)) Sfx.Play("Hurt", 0.35f);
            var on = Mathf.Floor(step) + 0.72f * Ease(0.02f, 0.5f, f) + 0.28f * Ease(0.55f, 1, f);
            walked = on * Stride;
            var across = new Vector3(7 * Mathf.Sin(walked * 0.011f), 0, 0);
            // Up over the good one, and down on to the bad one a good deal faster than you'd like.
            float dip = Hump(f - 0.5f, 0.5f) * going, rise = Hump(f, 0.5f) * going, breath = Mathf.Sin(Time.time * 3.1f);
            var resting = Ease(Breath.x - 0.3f, Breath.x + 0.3f, time) * (1 - Ease(Breath.y - 0.2f, Breath.y + 0.3f, time));
            // It gives way; your knees; and then the rest of you, over on your side.
            float knees = Ease(Falls, Falls + 0.42f, time), over = Ease(Falls + 1.25f, Falls + 1.95f, time);
            knees = Mathf.Pow(knees, 1.6f);
            over *= over;
            var high = Mathf.Lerp(Mathf.Lerp(43 + 1.2f * rise - 5.5f * dip + 0.5f * breath, 24, knees), 9, over);
            var lean = 15 + 9 * dip + 5 * resting + 42 * knees * (1 - over) - 4 * over;
            var turn = Quaternion.Euler(lean, 4 * Mathf.Sin(step * Mathf.PI * 2), -2 + 7 * dip - 4 * rise - 5 * resting) * Quaternion.identity;
            turn = Quaternion.Slerp(turn, Quaternion.Euler(6, 14, 84), over);
            var shoulders = From + across + new Vector3(-9 * over + 3.5f * resting, high, walked + 9 * knees + 16 * over);
            // At your own hands first, and then at how far there is to go.
            var mine = 1 - Ease(1.9f, 3, time);
            var down = Mathf.Lerp(9, 48, mine) + 7 * dip + 6 * resting + 52 * knees * (1 - over);
            var see = Quaternion.Euler(Mathf.Lerp(down, 4, over), 13 * Mathf.Sin(time * 0.62f) * going * (1 - mine) + 25 * Ease(Breath.x - 0.9f, Breath.x, time) * (1 - Ease(Breath.y, Breath.y + 0.5f, time)), (-3 + 8 * dip - 4 * rise) * (1 - over) + 66 * over);
            var eye = shoulders + turn * Eyes;
            // The left one holds you together. The right one's out for balance, and then it finds something to lean on.
            var ribs = (shoulders + turn * new Vector3(0.5f, -5 + 0.4f * breath, 8.2f), Palm(turn * new Vector3(0.1f, 0.1f, -1), turn * new Vector3(1, 0.25f, 0.1f)), Loose);
            var left = Mix(ribs, (eye + see * new Vector3(-5.5f, -4.5f, 17), Palm(see * new Vector3(0.15f, 0.2f, -1), see * new Vector3(0.12f, 1, 0.25f)), Loose), mine);
            var out_ = (shoulders + turn * new Vector3(10.5f - 1.5f * dip, 2.5f + 4 * dip + 1.5f * rise, 17.5f + 1.5f * dip), Palm(turn * new Vector3(-0.25f, -1, 0.15f), turn * new Vector3(0.25f, 0.1f + 0.2f * dip, 1)), Loose + 0.1f * dip);
            var right = Mix(out_, (eye + see * new Vector3(6, -5, 17.5f), Palm(see * new Vector3(-0.15f, 0.2f, -1), see * new Vector3(-0.12f, 1, 0.25f)), Loose), mine);
            right = Mix(right, (Post - new Vector3(1.9f, 0, 0), Palm(Vector3.right, new Vector3(0, 1, 0.55f)), Flat_), Ease(Breath.x - 0.9f, Breath.x - 0.1f, time) * (1 - Ease(Breath.y, Breath.y + 0.6f, time)));
            if (knees > 0)
            {
                // Down go your hands, for all the good it does.
                var floor = From + across + new Vector3(0, 1.9f, walked + 9);
                right = Mix(right, Mix((floor + new Vector3(8, 0, 11), Palm(Vector3.down, new Vector3(0.1f, 0, 1)), Flat_), Dropped(shoulders), over), knees);
                left = Mix(left, (floor + new Vector3(-8, 0, 10), Palm(Vector3.down, new Vector3(-0.1f, 0, 1)), Flat_), knees * (1 - over));
            }
            Move(dt, shoulders, turn, see, Mathf.Lerp(11, 15, knees), 0.55f, new Vector3(20 * rise - 6, 4 - 12 * rise + 10 * dip, 0) * (1 - knees) + new Vector3(62, 58, 0) * knees * (1 - 0.6f * over), left, right, Mathf.Lerp(8, 13, knees));
            var game = Game.I;
            if (passed(Falls + 0.4f) || passed(Falls + 1.9f))
            {
                Sfx.Play("Thud");
                Sfx.Play("Land");
                game.Player.Shake(0.8f);
                for (var i = 0; i < 6; i++) Fx.I.Smoke(new Vector3(shoulders.x, 4, shoulders.z + 12) + Random.insideUnitSphere * 20, 8);
            }
            if (passed(Falls)) Sfx.Play("Hurt");
            if (passed(0.3f) || passed(Breath.x) || passed(9)) Sfx.Play("Groan", 0.5f);
            if (passed(3.5f) || passed(8.3f))
            {
                // It hasn't finished coming down.
                Sfx.Play("Clobber", 0.6f);
                game.Player.Shake(0.5f);
                for (var i = 0; i < 9; i++) Fx.I.Smoke(shoulders + new Vector3(Random.Range(-60f, 60f), Random.Range(30f, 90f), Random.Range(70f, 190f)), 24);
            }
        }

        /// What you stop and lean on, where your hand goes: the near side of it. Three steps along. See Infirmary.NextDoor.
        public static Vector3 Post => new(Infirmary.Ruin.x + 26, 47, From.z + Stride * 3 + 17);

        Vector3 Fell => From + new Vector3(7 * Mathf.Sin(walked * 0.011f) - 9, 9, walked + 25);

        /// On your side in the road, with somebody's headlamps in your eyes.
        void Lie(float dt, System.Func<float, bool> passed)
        {
            var on = Fell;
            var turn = Quaternion.Euler(6, 14, 84);
            var breath = Mathf.Sin(Time.time * 2.2f);
            var look = Quaternion.Euler(Mathf.Lerp(4, -17, Ease(4.4f, 6.6f, time)), Mathf.Lerp(0, 5, Ease(4.4f, 6.6f, time)), Mathf.Lerp(66, 48, Ease(4, 7, time)) + breath);
            Move(dt, on + Vector3.up * (0.4f * breath), turn, look, 9, 0.7f, new(25, 24, 0),
                (on + turn * new Vector3(2.5f, -11.5f, 7.8f), Palm(turn * Vector3.back, turn * Vector3.right), Loose), Mix(Dropped(on), (Dropped(on).Item1 + new Vector3(0, 0.3f, 3), Dropped(on).Item2, Flat_), Hump(time - 3.2f, 1.6f)));
            // Round the corner, and up to you.
            var came = 1 - Mathf.Pow(1 - Mathf.Clamp01(time / 2.5f), 2);
            van.SetPositionAndRotation(new(on.x + 46, 0, Mathf.Lerp(on.z + 1150, on.z + 330, came)), Quaternion.Euler(0, 184, 0));
            if (passed(0.05f)) Sfx.Play("Brakes", 0.5f);
            if (passed(2.5f)) Sfx.Play("Clank");
            // She's got the trolley, and he's got a list.
            float walk = Ease(2.4f, 7.4f, time), hers = Ease(2.8f, 8.6f, time);
            Walk(sister, sisters, new(on.x + Mathf.Lerp(-30, -16, hers), 0, on.z + Mathf.Lerp(330, 150, hers)), 180, dt);
            trolley.SetPositionAndRotation(sister.position + new Vector3(0, 0, -52), Quaternion.identity);
            Walk(doctor, doctors, new(on.x + Mathf.Lerp(40, 27, walk), 0, on.z + Mathf.Lerp(310, 64, walk)), Mathf.Lerp(180, 205, walk), dt);
            doctors.aim = -30 * Ease(6, 7.4f, time);
            doctors.crouch = Mathf.Lerp(0.15f, 0.9f, Ease(7, 8, time));
        }

        /// Along on your back, with the lamps going over.
        void Carried(float dt, System.Func<float, bool> passed)
        {
            var along = Infirmary.Passage + new Vector3(0, 0, -60 + 168 * time + 10 * Mathf.Sin(time * 2));
            trolley.SetPositionAndRotation(along, Quaternion.identity);
            sister.SetPositionAndRotation(along + new Vector3(0, 0, -52), Quaternion.identity);
            doctor.SetPositionAndRotation(along + new Vector3(-31, 0, -8), Quaternion.Euler(0, 12, 0));
            (doctors.speed, sisters.speed, doctors.aim) = (150, 150, -14);
            var rattle = 0.35f * (Mathf.PerlinNoise(Time.time * 11, 0) - 0.5f);
            // Your feet are towards her, and your head's going first.
            var turn = Quaternion.LookRotation(new Vector3(0, 0.96f, -0.28f), new Vector3(0, 0.28f, 0.96f));
            var on = along + new Vector3(0, 46 + rattle, 21);
            var look = Quaternion.Euler(-34 + 7 * Mathf.Sin(time * 0.8f), 180 + 15 * Mathf.Sin(time * 0.9f + 0.6f), 5 * Mathf.Sin(time * 0.7f));
            Move(dt, on, turn, look, 30, 1, Vector3.zero, Over(on, turn, -1), Over(on, turn, 1), 30);
            Flat(Quaternion.LookRotation(Vector3.up, Vector3.forward));
            if (Mathf.Floor(time / 0.62f) != Mathf.Floor((time - dt) / 0.62f)) Sfx.Play("Clank", 0.14f);
        }

        /// Hands folded, as if for somebody to come and look at.
        static (Vector3, Quaternion, float) Over(Vector3 on, Quaternion turn, int s) =>
            (on + turn * new Vector3(s * 8, -15 - 1.4f * s, 7.4f + 0.7f * s), Palm(turn * new Vector3(0, 0, -1), turn * new Vector3(-s, -0.35f, 0.1f)), Loose);

        /// Your legs laid out along something, whatever the top half of you is doing.
        void Flat(Quaternion turn)
        {
            foreach (var side in new[] { "L", "R" })
            {
                foreach (var bone in new[] { "Thigh", "Shin", "TailF", "TailB" }) you.Turn(bone + side, turn * Quaternion.Euler(0, 0, side == "L" ? -4 : 4));
                you.Turn("Foot" + side, turn * Quaternion.Euler(-12, 0, side == "L" ? -14 : 14));
            }
        }

        /// Sat up in bed or on the table, so many degrees back.
        static readonly Quaternion Propped = Quaternion.Euler(-52, 0, 0), Along = Quaternion.LookRotation(Vector3.up, Vector3.back);

        void Ward(float dt)
        {
            var on = Infirmary.Bed + new Vector3(0, 43 + 0.35f * Mathf.Sin(Time.time * 1.9f), -17);
            doctor.SetPositionAndRotation(Infirmary.Bed + new Vector3(35, 0, 22), Quaternion.Euler(0, 222, 0));
            doctors.aim = -8 + 5 * Mathf.Sin(time * 1.1f);
            doctors.aim -= 14 * Ease(13, 13.8f, time);
            // Him; your own hands; him; the flowers; and him again.
            var (pitch, yaw) = time switch { < 1.6f => (2, 4), < 4.5f => (-7, 42), < 6.8f => (17, 2), < 8.3f => (-8, 40), < 10.3f => (-7, -52), _ => (-8, 41) };
            // They come up so you can see whose they are; and later one of them comes up off the bed, and it's too heavy for you.
            float seen = Ease(4.3f, 5.1f, time) * (1 - Ease(6.5f, 7.3f, time)), lift = Hump(time - 11.9f, 2.6f);
            var eye = on + Propped * Eyes;
            (Vector3, Quaternion, float) Up(int s) => (eye + Quaternion.Euler(17, 2, 0) * new Vector3(s * 6, -3.5f, 18), Palm(new Vector3(-0.15f * s, 0.35f, -1), new Vector3(-0.12f * s, 1, 0.35f)), 0.84f + 0.12f * Mathf.Sin(time * 3.4f + s));
            var left = Mix(Over(on, Propped, -1), Up(-1), seen);
            var right = Mix(Mix(Over(on, Propped, 1), Up(1), seen), (on + Propped * new Vector3(11, -4, 14), Palm(new Vector3(-0.2f, -0.6f, 1), new Vector3(0.3f, 1, 0.5f)), 0.88f), lift);
            Move(dt, on, Propped, Quaternion.Euler(pitch + Mathf.Sin(time * 1.3f), yaw, 2 * Mathf.Sin(time * 0.9f)), 8, 0.9f, Vector3.zero, left, right, 5);
            Flat(Along);
        }

        void Theatre(float dt, System.Func<float, bool> passed)
        {
            var on = Infirmary.Table + new Vector3(0, 48.5f + 0.4f * Mathf.Sin(Time.time * 2.6f), -19);
            var heave = tugged < 0.35f ? Mathf.Sin(Mathf.PI * tugged / 0.35f) : 0;
            on += new Vector3(0, 1.6f, 1.2f) * heave;
            taker.SetPositionAndRotation(Infirmary.Table + new Vector3(23 - 2 * heave, 0, -4), Quaternion.Euler(0, 255, 0));
            surgeon.SetPositionAndRotation(Infirmary.Table + new Vector3(-42, 0, 34), Quaternion.Euler(0, 125, 0));
            takers.aim = -22;
            takers.flinch = 0.4f * heave;
            var chest = on + Propped * new Vector3(-2.4f, -6.5f, 6);
            // In, and up with it; and he'll have back whatever you've pulled, until you don't let him.
            var got = Ease(Cuts + 0.35f, Cuts + Draws, time);
            var back = (pulls + 1.6f * heave) / (Pulls + 1);
            held = Mathf.Lerp(held, got * (1 - back), 1 - Mathf.Exp(-(heave > 0 ? 22 : 5) * dt));
            var up = (Propped * new Vector3(0, 0.2f, 1)).normalized;
            var strain = gripped >= 0 ? 0.5f * new Vector3(Mathf.PerlinNoise(Time.time * 15, 0) - 0.5f, Mathf.PerlinNoise(0, Time.time * 15) - 0.5f, 0) : Vector3.zero;
            var there = chest + up * (High * held + 9 * (1 - Ease(Cuts - 0.5f, Cuts, time))) + strain;
            heart.gameObject.SetActive(time > Cuts + 0.3f);
            heart.SetPositionAndRotation(there, Quaternion.LookRotation(Propped * Vector3.up, up));
            heart.localScale = Vector3.one * (1 + 0.09f * Hump(Mathf.Repeat(Time.time, 0.62f), 0.3f));
            // Waiting over you, down and in, and out again with what he came for.
            var from = taker.position + new Vector3(-6, 0, 6);
            takes = Quaternion.LookRotation(new Vector3(there.x - from.x, 0, there.z - from.z));
            var ready = taker.position + taker.rotation * new Vector3(6, 45 + 0.8f * Mathf.Sin(time * 1.7f), 14);
            taking = Vector3.Lerp(ready, there, Ease(Cuts - 0.7f, Cuts, time));
            var left = (on + Propped * new Vector3(-13, -17, 1), Palm(Vector3.down, new Vector3(0, 0, 1)), Loose);
            var right = (on + Propped * new Vector3(13, -17, 1), Palm(Vector3.down, new Vector3(0, 0, 1)), Loose + 0.25f * heave);
            if (gripped >= 0) left = (there - Propped * new Vector3(3.4f, 4.4f, 1.2f) + up * 0.6f, Palm(Propped * new Vector3(0.8f, 0.1f, -0.5f), Propped * new Vector3(0.35f, 0.9f, 0.3f)), 0.1f);
            var look = time < Cuts - 1 ? Quaternion.Euler(-18 + 3 * Mathf.Sin(time), Mathf.Lerp(0, 34, Ease(0.9f, 1.8f, time)), 3 * Mathf.Sin(time * 0.8f)) : Quaternion.Euler(Mathf.Lerp(27, 17, got) - 5 * heave, Mathf.Lerp(6, 12, got), 4 * heave);
            Move(dt, on, Propped, look, 14, 0.6f, Vector3.zero, left, right, 17);
            Flat(Along);
            var game = Game.I;
            if (passed(Cuts))
            {
                game.Health.flash = 1;
                game.Player.Shake(1);
                Sfx.Play("Hurt");
                Sfx.Play("Squelch");
                Sfx.Play("Rip");
                Fx.I.Blood(chest + up * 3 + Vector3.forward * 4, Vector3.forward * 1.5f, 30, 0.4f);
            }
            if (passed(Cuts + 0.7f)) Sfx.Play("Splat");
            if (Mathf.Floor(time / 0.62f) != Mathf.Floor((time - dt) / 0.62f)) Sfx.Play("Heartbeat", time > Cuts ? 1 : 0.5f, 0.02f);
        }

        /// Off the table and on to your feet, and he's gone for somebody else.
        void Rise(float dt)
        {
            var t = Ease(0, Lasts[(int)Part.Rise], time);
            var stood = Game.I.Level.spawn + Vector3.up * (Kit.I.movement.eyeHeight - 8);
            var turn = Quaternion.Slerp(Propped, Quaternion.identity, t);
            var on = Vector3.Lerp(Infirmary.Table + new Vector3(0, 48.5f, -19), stood, t) + Vector3.up * (8 * Mathf.Sin(Mathf.PI * t));
            var chest = on + turn * new Vector3(-2.4f, -6.5f, 6);
            // Back in where it came from, with the flat of your hand.
            var inside = Ease(0, 0.28f, time);
            heart.position = Vector3.Lerp(chest + turn * new Vector3(0, 0, 4), chest - turn * new Vector3(0, 0, 3), inside);
            heart.gameObject.SetActive(inside < 1);
            var away = Ease(0.25f, 1.6f, time);
            Walk(taker, takers, Infirmary.Table + new Vector3(Mathf.Lerp(28, 400, away * away), 0, -4), Mathf.Lerp(255, 90, Ease(0, 0.4f, time)), dt);
            takers.aim = 0;
            takes = taker.rotation;
            taking = taker.position + takes * new Vector3(10, 38, 11 + 5 * Mathf.Sin(time * 11));
            Move(dt, on, turn, Quaternion.Slerp(Quaternion.Euler(20, 3, 0), Quaternion.identity, t) * Quaternion.Euler(0, 0, 7 * Mathf.Sin(Mathf.PI * t)), 16, 0.8f, new Vector3(30, 20, 0) * (1 - t),
                (chest + turn * new Vector3(-3, -4, 2 + 2 * (1 - inside)), Palm(turn * Vector3.back, turn * new Vector3(0.6f, 0.8f, 0)), Loose), (on + turn * new Vector3(13, -17, 4), Palm(Vector3.down, turn * Vector3.forward), Flat_), 14);
        }

        /// His own arm, all the way from his shoulder, once the rest of him's been put where it is.
        void LateUpdate()
        {
            if (Now < Part.Theatre || !Game.I.Playing) return;
            his.Reach("ArmR", "ForeR", "HandR", taking - takes * Grab, takes * new Vector3(0.9f, -0.6f, -0.2f), takes);
        }

        /// How shut your eyes are, 0..1.
        float Lids => Now switch
        {
            Part.Limp => Mathf.Max(1 - Ease(0.2f, 1.3f, time), 0.5f * Hump(time - Breath.x - 0.7f, 0.7f), Ease(13.9f, 15, time)),
            Part.Found => Mathf.Max(1 - 0.75f * Ease(0.4f, 1.3f, time) - 0.25f * Ease(3, 4, time), Hump(time - 5.4f, 0.7f) * 0.9f, Ease(9.2f, 10.3f, time)),
            Part.Carried => Mathf.Max(1 - Ease(0.1f, 0.9f, time), Hump(time - 3.2f, 0.8f), Ease(6.9f, 7.8f, time)),
            Part.Ward => Mathf.Max(1 - 0.5f * Ease(0.3f, 0.9f, time) - 0.5f * Ease(1.3f, 2.4f, time), 0.6f * Hump(time - 12.6f, 0.9f), Ease(14, 15.2f, time)),
            Part.Theatre => 1 - Ease(0.5f, 1.6f, time),
            _ => 0,
        };
        /// Behind them it's dark as well, or there'd be a crack of light where they meet.
        float Shut => Mathf.InverseLerp(0.96f, 1, Lids);

        public void Draw()
        {
            float wide = Paint.Width, tall = Paint.Height, middle = Mathf.Round(wide / 2), shut = Mathf.Round(tall / 2 * Mathf.Clamp01(Lids));
            if (Now is Part.Found or Part.Ward) Paint.Cover("Flatline", 0.5f * (1 - Mathf.Clamp01(time / 6)));
            if (Game.I.Health.flash > 0) Paint.Cover("Hurt", Game.I.Health.flash);
            Ritual.Lower(shut);
            if (Now == Part.Theatre && time > Cuts + Draws && Mathf.Repeat(Time.time, gripped < 0 ? 0.8f : 0.3f) < (gripped < 0 ? 0.55f : 0.2f))
                Paint.Text($"[{GameInput.Name(Act.Fire)}] {(gripped < 0 ? "THAT'S YOURS. TAKE HOLD OF IT" : "PULL")}", middle, Mathf.Round(tall / 2) + 44, "Body", new Color(1, 0.72f, 0.3f), 0.5f, new Color32(14, 9, 10, 230));
            if (Now < Part.Theatre && (Now > Part.Limp || time > 1.5f)) Paint.Text($"[{GameInput.Name(Act.Jump)}] SKIP", wide - 8, tall - 14, "Small", new Color(0.55f, 0.5f, 0.45f, 0.8f), 1);
        }
    }
}
