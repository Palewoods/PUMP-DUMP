using UnityEngine;

namespace PumpDump
{
    /// Tom Morrow's helicopter: how it waits for you, what happens when you catch hold of it, and the way down.
    /// Nothing in it goes straight from one pose to the next. You hang by your wrists from a skid that's moving, and
    /// everything else is pulled after that; the scene only says what everybody's trying to do.
    public class Getaway : MonoBehaviour
    {
        public enum Part { Off, Waiting, Hanging, Falling, Through, Over }
        public const float Leaves = 26;
        /// When you've got hold, when a boot comes down on your left hand, and when it's your face.
        const float Caught = 0.4f, Stamped = 4.74f, Booted = 8.62f;
        /// How long the way down takes, where it goes over, and how far it is from the skylight to the floor.
        const float FallTime = 2.7f, Turns = 0.95f, Lands = 1.75f, Depth = 620;
        const float Gravity = 520, Long = 22, Skid = 78;
        /// Along the skid: your left hand and your right.
        static readonly float[] Along = { 5, 23 };
        /// From your wrist to the middle of what you're holding, for the right hand.
        static readonly Vector3 Palm = new(0.7f, 4.8f, 2.7f);

        /// What each part of Tom Morrow is after, from when, and how hard: in the helicopter's own space.
        static readonly (float at, Vector3 to, float quick)[] Hips =
        {
            (0, new(14, -1.5f, 14), 6), (1.6f, new(23, -7, 15), 5), (2.2f, new(31, -36, 16), 6), (4.1f, new(29, -35, 18), 8), (4.62f, new(36, -47, 15), 18),
            (5.05f, new(29, -36, 15), 5), (6.4f, new(33, -44, 11), 5), (8.1f, new(29, -37, 9), 9), (8.47f, new(41, -53, 14), 20), (9, new(17, -4, 14), 3),
        }, Left =
        {
            (0, new(17, -30.3f, 19), 9), (1.6f, new(33, -36, 21), 8), (1.95f, new(34, -58.2f, 22), 9), (6.35f, new(41, -53, 23), 8), (6.85f, new(43.5f, -72.6f, 23), 9),
            (8.1f, new(45, -48, 21), 10), (8.5f, new(52, -76, 16), 30), (8.95f, new(34, -54, 20), 7), (9.6f, new(17, -30.3f, 19), 5),
        }, Right =
        {
            (0, new(15, -30.3f, 9), 9), (2.2f, new(29, -40, 9), 8), (2.55f, new(35, -58.2f, 9), 9), (4.1f, new(43, -41, 7), 9), (4.63f, new(43.5f, -72.6f, 5), 36),
            (5.1f, new(41, -54, 6), 7), (5.5f, new(35, -58.2f, 8), 8), (9.2f, new(15, -30.3f, 9), 5),
        }, Lean = // forwards, round, over
        {
            // Round far enough that the clipboard isn't in front of his face.
            (0, new(10, 12, 0), 5), (1.6f, new(24, 34, 0), 5), (2.6f, new(26, 40, -4), 5), (4.1f, new(-4, 34, 6), 8), (4.62f, new(34, 46, -4), 16), (5.1f, new(8, 0, 0), 5),
            (6.4f, new(30, 38, 4), 5), (8.1f, new(0, 44, -6), 9), (8.47f, new(-14, 30, 4), 16), (9, new(14, 10, 0), 4),
        }, Toes = // up, round
        {
            (0, new(0, 0, 0), 9), (4.1f, new(24, 0, 0), 9), (4.63f, new(-4, 0, 0), 30), (5.1f, new(0, 0, 0), 9), (8.1f, new(30, 0, 0), 9), (8.5f, new(58, 0, 0), 26), (9, new(0, 0, 0), 6),
        };
        /// What anybody says, and when.
        static readonly (float at, string words)[] Script = { (0.3f, "OH, FOR PITY'S SAKE"), (2.7f, "THIS IS A PRIVATE AIRCRAFT"), (5.3f, "NO, YOU'RE NOT ON THE LIST"), (7.7f, "I'LL SEE YOU TOMORROW") };
        /// Which finger of your right hand goes next: the little one first.
        static readonly (float at, int which)[] Slips = { (7.15f, 3), (7.6f, 2) };

        public Part Now { get; private set; }
        /// Where your eyes are, once it's got you.
        public (Vector3 at, Quaternion turn)? Eyes { get; private set; }
        /// Seconds into this part.
        public float Time_ { get; private set; }
        /// How far one arm's having to go to keep hold, or nothing if it isn't.
        public float Stretch(int i) => holding[i] ? (wrists[i].at - Shoulder(i)).magnitude : 0;
        public Vector3 Bar => heli.TransformPoint(new(46, -Skid, 14));

        Transform heli, rotor, tail, tom;
        Rig him, you;
        AudioSource blades, wind;
        Vector3 floorAt, landing;

        // The helicopter: where it set off from, and what your weight does to it.
        Vector3 off, drift;
        Pull rock;
        // Tom Morrow, in the helicopter's space.
        Pull hips, left, right, lean, toes;
        Swing glance;
        // You: between your shoulders, which way you face, and which way you look.
        Vector3 at, going, was;
        Swing facing, looking;
        /// Your wrists from there; how far each finger has let go; your thighs, and the rest of you after them.
        readonly Pull[] wrists = new Pull[2];
        readonly float[,] open = new float[2, 5], opening = new float[2, 5];
        readonly bool[] holding = new bool[2];
        Pull legs, twist;
        float reach = Long, slack;
        Vector3 startedAt, startedGoing, startedEye;
        Quaternion startedTurn, startedLook;
        // The way down.
        Vector3 felt, shoved, backwards;
        float pull;
        (Transform piece, Vector3 going, Vector3 spin)[] shards = { };

        public static Getaway Put(Transform parent, Transform tom, Vector3 floorAt)
        {
            var one = new GameObject("Getaway").AddComponent<Getaway>();
            one.transform.SetParent(parent, false);
            (one.tom, one.floorAt, one.landing) = (tom, floorAt, floorAt + Levels.Skylight);
            one.him = new Rig(tom);
            one.heli = Instantiate(Kit.I.Prop("Chopper"), one.transform).transform;
            one.rotor = new GameObject("Rotor").transform;
            one.rotor.SetParent(one.heli, false);
            one.rotor.localPosition = new(0, 88, 0);
            Instantiate(Kit.I.Prop("Rotor"), one.rotor);
            one.tail = new GameObject("Tail").transform;
            one.tail.SetParent(one.heli, false);
            one.tail.localPosition = new(12, 62, -262);
            Instantiate(Kit.I.Prop("Rotor"), one.tail).transform.localScale *= 0.2f;
            // A light on in the back, and one on the step.
            foreach (var (where, range, power) in new[] { (new Vector3(6, 26, 14), 150f, 0.35f), (new Vector3(120, -70, -30), 340f, 0.9f) })
            {
                var glow = new GameObject("Glow").AddComponent<Light>();
                glow.transform.SetParent(one.heli, false);
                glow.transform.localPosition = where;
                (glow.color, glow.range, glow.intensity) = (new(1, 0.8f, 0.55f), range, Fx.Bright(power));
            }
            AudioSource Loop(string name)
            {
                var source = one.heli.gameObject.AddComponent<AudioSource>();
                (source.clip, source.loop, source.volume, source.spatialBlend) = (System.Array.Find(Kit.I.sounds, s => s.name == name), true, 0, 0);
                return source;
            }
            (one.blades, one.wind) = (Loop("Blades"), Loop("Wind"));
            one.you = new Rig(Instantiate(Kit.I.Prop("Dangling"), one.transform).transform);
            one.you.body.gameObject.SetActive(false);
            one.Hover(new(0, 1600, -5200), 180, 0);
            return one;
        }

        Vector3 Local(float x, float y, float z) => LevelBuilder.V(x, y, z) + floorAt;

        void Hover(Vector3 where, float yaw, float bank) => heli.SetPositionAndRotation(Local(where.x, where.y, where.z), Quaternion.Euler(0, yaw, bank));

        /// In it comes, with him already in the door.
        public void Come()
        {
            (Now, Time_) = (Part.Waiting, 0);
            tom.gameObject.SetActive(true);
            tom.GetComponent<Actor>().speed = 0;
            tom.SetParent(heli, false);
            tom.localPosition = new(16, -33, 14);
            tom.localRotation = Quaternion.Euler(0, 90, 0);
            tom.localScale = Vector3.one * 0.9f;
            blades.Play();
            wind.Play();
            Wait();
        }

        /// Down past the edge, and then away by inches.
        void Wait()
        {
            var t = Time_;
            var arrived = Mathf.SmoothStep(0, 1, t / 4);
            var gone = Mathf.Clamp01((t - 9) / (Leaves - 9));
            var where = Vector3.Lerp(new(700, 900, -5400), new(0, 196 + 34 * gone, Levels.Terrace - 60 - 90 * gone), arrived);
            Hover(where + new Vector3(9 * Mathf.Sin(t * 0.9f), 6 * Mathf.Sin(t * 1.6f), 0), 90 + 60 * (1 - arrived), 3 * Mathf.Sin(t * 1.1f) + 14 * (1 - arrived));
        }

        /// You've jumped for it.
        public void Grab(Vector3 feet, Vector3 speed, Vector3 eye, Quaternion look)
        {
            (Now, Time_) = (Part.Hanging, 0);
            off = heli.position;
            rock = new() { at = new(0, 0, Mathf.DeltaAngle(0, heli.eulerAngles.z)) };
            tom.GetComponent<Actor>().enabled = false;
            (hips.at, left.at, right.at, lean.at) = (Hips[0].to, Left[0].to, Right[0].to, Lean[0].to);
            glance.at = heli.rotation * Quaternion.Euler(0, 90, 0);
            (startedAt, startedGoing, startedEye, startedLook) = (feet + Vector3.up * 57, Vector3.ClampMagnitude(speed, 700), eye, look);
            startedTurn = Quaternion.Euler(0, look.eulerAngles.y, 0);
            (at, going, facing.at, looking.at) = (startedAt, startedGoing, startedTurn, look);
            for (var i = 0; i < 2; i++)
            {
                wrists[i] = new() { at = startedTurn * new Vector3(i == 0 ? -9 : 9, -16, 10) };
                for (var f = 0; f < 5; f++) open[i, f] = opening[i, f] = 0.8f;
            }
            you.body.gameObject.SetActive(true);
            Noise("Whoosh");
            Eyes = (eye, look);
            Show();
        }

        /// Called once a picture, not once a step: at sixty steps a second you can see the steps.
        public void Move(float dt)
        {
            if (Now is Part.Off or Part.Over) return;
            for (var left_ = dt; left_ > 0; left_ -= 1 / 120f)
            {
                var step = Mathf.Min(left_, 1 / 120f);
                Time_ += step;
                if (Now == Part.Hanging) Hang(step);
                else if (Now is Part.Falling or Part.Through) Fall(step);
                if (Now == Part.Over) break;
            }
            var loud = Now == Part.Waiting ? Mathf.Clamp01(Time_ * 0.5f) : Now == Part.Hanging ? 1 : Mathf.Clamp01(1 - Time_ / FallTime);
            blades.volume = 0.75f * Settings.Loudness("Blades") * loud;
            wind.volume = Settings.Loudness("Wind") * (Now == Part.Waiting ? 0 : Now == Part.Hanging ? 0.4f : 0.4f + 0.6f * Mathf.Clamp01(Time_ / 1.5f));
            rotor.Rotate(0, 1500 * dt, 0, Space.Self);
            tail.localRotation = Quaternion.Euler(0, 0, 90) * Quaternion.Euler(0, Time.time * 2100 % 360, 0);
            if (Now == Part.Waiting) Wait();
            else Show();
        }

        static (Vector3 to, float quick) Cue((float at, Vector3 to, float quick)[] all, float t)
        {
            var i = all.Length - 1;
            while (i > 0 && all[i].at > t) i--;
            return (all[i].to, all[i].quick);
        }

        static void Follow(ref Pull part, (float at, Vector3 to, float quick)[] all, float t, float stiff, float dt)
        {
            var (to, quick) = Cue(all, t);
            part.To(to, quick, stiff, dt);
        }

        /// Everything he does, and where it's got to.
        void Boss(float t, float dt)
        {
            Follow(ref hips, Hips, t, 0.75f, dt);
            Follow(ref left, Left, t, 0.85f, dt);
            Follow(ref right, Right, t, 0.85f, dt);
            Follow(ref lean, Lean, t, 0.6f, dt);
            Follow(ref toes, Toes, t, 0.7f, dt);
            // Your face, wherever it's got to.
            if (t is > 8.47f and < 8.8f && Eyes is { } face) left.To(heli.InverseTransformPoint(face.at + face.turn * new Vector3(1, 1, 5)), 26, 0.8f, dt);
            // Through your fingers, but not through the skid.
            if (left.at.x > 41) left.at.y = Mathf.Max(left.at.y, t > 8.3f ? -100 : -72.8f);
            if (right.at.x > 41) right.at.y = Mathf.Max(right.at.y, -72.8f);
            // At you, except when there's paperwork.
            var head = him["Head"].position;
            var paper = heli.rotation * Quaternion.Euler(0, 90, 0) * Quaternion.Euler(42, 10, 0);
            var at_ = Quaternion.LookRotation((Eyes?.at ?? startedEye) - head, heli.up);
            glance.To(Quaternion.Slerp(heli.rotation * Quaternion.Euler(0, 90, 0), t is > 5.1f and < 6.3f ? paper : at_, 0.75f), 8, 0.8f, dt);
        }

        bool Passed(float when, float dt) => Time_ >= when && Time_ - dt < when;

        Vector3 Shoulder(int i) => facing.at * new Vector3(i == 0 ? -7.2f : 7.2f, 0, 0);

        /// How your hands are on the bar: they roll round it a little as you swing.
        Quaternion Hold()
        {
            var on = Quaternion.LookRotation(-heli.right, heli.up);
            var arm = Quaternion.Inverse(on) * (at - Bar);
            var over = Mathf.DeltaAngle(35, Mathf.Atan2(-arm.z, -arm.y) * Mathf.Rad2Deg);
            return on * Quaternion.Euler(Mathf.Clamp(0.55f * over, -35, 35), 0, 0);
        }

        Vector3 Wrist(int i, Quaternion hold) => heli.TransformPoint(new(46, -Skid, Along[i])) - hold * new Vector3(i == 0 ? -Palm.x : Palm.x, Palm.y, Palm.z);

        void Hang(float dt)
        {
            var t = Time_;
            foreach (var (when, words) in Script) if (Passed(when, dt)) Say(words);

            // Up and away, leaning off from you, and pulled about by whatever you do.
            var up = Mathf.SmoothStep(0, 1, t / 11);
            rock.To(new(0, 0, 13 * Mathf.SmoothStep(0, 1, t / 3) + 2 * Mathf.Sin(t * 1.3f)), 3.2f, 0.35f, dt);
            var before = Bar;
            heli.SetPositionAndRotation(off + new Vector3(60 * up, 520 * up + rock.at.y, 1100 * up * up), Quaternion.Euler(6 * up, 90 - 16 * up + rock.at.x, rock.at.z));
            var carried = dt > 0 ? (Bar - before) / dt : Vector3.zero;
            Boss(t, dt);

            var hold = Hold();
            for (var i = 0; i < 2; i++)
                if (Passed(Caught + 0.09f * (1 - i), dt))
                {
                    holding[i] = true;
                    for (var f = 0; f < 5; f++) opening[i, f] = 0;
                    Noise(i == 0 ? "Thud" : "Clank");
                    Jolt(0.45f);
                    rock.going += new Vector3(0, -26, -20);
                    if (i == 1) (going, reach) = (carried - 55 * heli.right + 90 * Vector3.down, Long);
                }

            // Pulling yourself up, twice; hanging at the end of your arms the rest of the time.
            var hauling = t is > 3 and < Stamped or > 7.95f;
            if (Passed(3, dt) || Passed(7.95f, dt)) Noise("Heave", 0.8f);
            reach = Mathf.MoveTowards(reach, hauling ? 13.5f : Long, dt * (hauling ? t > 7 ? 21 : 9.5f : 160));

            if (Passed(Stamped, dt))
            {
                holding[0] = false;
                for (var f = 0; f < 5; f++) opening[0, f] = 0.75f + 0.08f * f;
                Hurt(1.3f);
                going += heli.right * 105 + heli.forward * 60;
                wrists[0].going = facing.at * new Vector3(-150, -70, -60);
                twist.going.y -= 330;
                rock.going += new Vector3(0, 14, 22);
            }
            // A last reach for it, and not quite.
            var reaching = t is > 5.9f and < 6.95f;
            if (Passed(5.9f, dt)) going -= heli.right * 60 + heli.forward * 40;
            foreach (var (when, which) in Slips)
                if (Passed(when, dt))
                {
                    opening[1, which] = 1;
                    slack += 0.8f;
                    going += Vector3.down * 34;
                    Noise("Squelch", 0.7f);
                    Jolt(0.3f);
                }
            // His heel, going to and fro on them.
            if (t is > 7 and < 8) left.going += new Vector3(0, 0, 60 * Mathf.Cos(t * 9)) * dt;

            var still = 1 - Mathf.SmoothStep(0, 1, t / Caught);
            if (!holding[1])
            {
                // Through the air to it, and your hands ahead of you.
                var k = Mathf.Clamp01(t / Caught);
                var there = Bar + heli.right * 15 + Vector3.down * 24;
                float a = 2 * k * k * k - 3 * k * k + 1, b = k * k * k - 2 * k * k + k, c = 1 - a, d = k * k * k - k * k;
                var next = a * startedAt + b * Caught * startedGoing + c * there + d * Caught * (carried - 120 * heli.right);
                going = dt > 0 ? (next - at) / dt : going;
                at = next;
                facing.at = Quaternion.Slerp(startedTurn, Quaternion.LookRotation(Movement.Flat(-heli.right)), Mathf.SmoothStep(0, 1, k));
            }
            else
            {
                was = going;
                // Your own weight, the air, and the wash off the blades keeping you out from under it.
                var gust = new Vector3(Mathf.PerlinNoise(t * 1.7f, 3) - 0.5f, 0, Mathf.PerlinNoise(5, t * 1.4f) - 0.5f) * 170;
                going += (Vector3.down * Gravity + Movement.Flat(heli.right).normalized * 290 + gust - 0.3f * going - 0.95f * (going - carried)) * dt;
                if (reaching) going += Vector3.up * (130 * dt);
                at += going * dt;
                for (var i = 0; i < 2; i++)
                {
                    if (!holding[i]) continue;
                    var arm = Wrist(i, hold) - at - Shoulder(i);
                    var over = arm.magnitude - reach - slack;
                    if (over <= 0) continue;
                    var way = arm.normalized;
                    at += way * (over * (holding[0] && holding[1] ? 0.6f : 1));
                    going -= way * Mathf.Min(0, Vector3.Dot(going - carried, way));
                }
                var middle = holding[0] ? Bar : Wrist(1, hold);
                twist.To(new(0, holding[0] ? 0 : reaching ? 10 : -26 + 20 * Mathf.Sin(t * 1.9f), 0), 3.4f, 0.32f, dt);
                var top = Vector3.Lerp(Vector3.up, (middle - at).normalized, 0.7f);
                facing.To(Quaternion.LookRotation(Vector3.ProjectOnPlane(Quaternion.Euler(0, twist.at.y, 0) * -heli.right, top), top) * Quaternion.Euler(0, 0, holding[0] ? 0 : 15), 9, 0.45f, dt);
            }

            for (var i = 0; i < 2; i++)
            {
                var on = Wrist(i, hold) - at;
                if (holding[i]) wrists[i].at = on;
                else if (t < Stamped) wrists[i].at = Vector3.Lerp(startedTurn * new Vector3(i == 0 ? -9 : 9, -16, 10), on, Mathf.SmoothStep(0, 1, t / (Caught + 0.09f * (1 - i)))) + facing.at * new Vector3(0, 0, 5 * Mathf.Sin(Mathf.PI * Mathf.Clamp01(t / Caught)));
                else
                {
                    // Dead weight, or the length of a finger short.
                    if (reaching) for (var f = 0; f < 5; f++) opening[0, f] = 0.62f;
                    var want = reaching ? Vector3.ClampMagnitude(on + heli.right * 2 - Shoulder(0), Long - 0.4f) + Shoulder(0) : Shoulder(0) + facing.at * new Vector3(-6, -18, 4) - 0.03f * (going - carried);
                    wrists[0].To(want, reaching ? 9 : 7, reaching ? 0.7f : 0.28f, dt);
                }
            }
            Fingers(dt);

            // Legs: they get there last, and they're trying to find something to stand on.
            var shoved_ = holding[1] ? Quaternion.Inverse(facing.at) * (going - was) / Mathf.Max(dt, 1e-4f) : Vector3.zero;
            var kicking = hauling ? 1.7f : t > Stamped && t < 6 ? 1.3f : 0.6f;
            var tread = Mathf.Sin(t * 5.6f) * 15 * kicking;
            legs.To(new(Mathf.Clamp(16 - 0.05f * shoved_.z + tread, -45, 80), Mathf.Clamp(16 - 0.05f * shoved_.z - tread, -45, 80), Mathf.Clamp(-0.03f * shoved_.x, -20, 20)), 6, 0.4f, dt);

            // Your eyes: the bar, the drop, him, your hand, the drop again, him, your fingers, his sole.
            var eye = Eye();
            Vector3 Of(float x, float y, float z) => heli.TransformPoint(new(x, y, z)) - eye;
            var (see, quick) = t switch
            {
                < 1.5f => (Of(20, -40, 14), 12f),
                < 2.6f => (facing.at * new Vector3(0.18f, -1, 0.3f), 5.5f),
                < 4.6f => (Of(28, -36, 13), 5.5f),
                < 4.95f => (Of(44, -74, 2), 12f),
                < 5.9f => (facing.at * new Vector3(-0.55f, -0.85f, 0.42f), 6f),
                < 6.95f => (Of(28, -38, 9), 6f),
                < 7.9f => (Of(38, -58, 20), 6f),
                _ => (Of(left.at.x, left.at.y + 4, left.at.z), 9f),
            };
            see.Normalize();
            var front = facing.at * Vector3.forward;
            // Never quite straight up, or there'd be no telling which way round you were.
            if (t is < 4.6f or > 5.9f) see += front * Mathf.Max(0, 0.27f - Vector3.Dot(see, front));
            var level = Vector3.Slerp(facing.at * Vector3.up, Vector3.up, 0.45f) * 0.5f - front * see.y;
            looking.To(Quaternion.LookRotation(see, level), quick, 0.72f, dt);
            if (still > 0) looking.at = Quaternion.Slerp(looking.at, startedLook, still);
            eye = Vector3.Lerp(Eye(), startedEye + (at - startedAt), still);
            // Everything you've got, and it shakes.
            var strain = hauling ? 0.9f : 0.35f;
            Eyes = (eye, looking.at * Quaternion.Euler(strain * (Mathf.PerlinNoise(t * 13, 0) - 0.5f), strain * (Mathf.PerlinNoise(0, t * 13) - 0.5f), 2 * strain * (Mathf.PerlinNoise(t * 9, 7) - 0.5f)));

            if (t < Booted) return;
            Hurt(1.6f);
            Noise("Whoosh");
            (Now, Time_) = (Part.Falling, 0);
            holding[1] = false;
            for (var i = 0; i < 2; i++) for (var f = 0; f < 5; f++) opening[i, f] = 0.55f + 0.09f * f;
            (felt, drift, backwards) = (at, carried, Movement.Flat(heli.right).normalized);
            shoved = Vector3.ClampMagnitude(going, 200) + backwards * 130 + Vector3.up * 40;
            pull = 2 * (felt.y + shoved.y * FallTime - landing.y - 14) / (FallTime * FallTime);
            looking.going += facing.at * new Vector3(-9, 0, 2);
            facing.going += facing.at * new Vector3(-3, 0, 1);
        }

        void Hurt(float hard)
        {
            Noise("Clobber");
            Noise("Hurt");
            Jolt(hard);
            if (Game.I) Game.I.Health.flash = 0.7f;
        }

        // The tests run it with no game round it.
        static void Noise(string name, float loud = 1) { if (Game.I) Sfx.Play(name, loud); }
        static void Jolt(float hard) { if (Game.I) Game.I.Player.Shake(hard); }
        static void Say(string words) { if (Game.I) Hunter.Shout(words, true); }

        /// Your head goes back to look up, and well forward to look down.
        Vector3 Eye() => at + facing.at * (new Vector3(0, 6.5f, 0.2f) + Mathf.Clamp01(-(looking.at * Vector3.forward).y) * new Vector3(0, 2, 4)) + looking.at * new Vector3(0, 2.8f, 3);

        void Fingers(float dt)
        {
            for (var i = 0; i < 2; i++)
                for (var f = 0; f < 5; f++) open[i, f] = Mathf.Lerp(open[i, f], opening[i, f] * (holding[i] ? 1 : 1 + 0.12f * Mathf.Sin(Time_ * 7 + f)), 1 - Mathf.Exp(-(opening[i, f] > 0 ? 13 : 34) * dt));
        }

        /// On your back watching it go; over; and then watching what's coming.
        void Fall(float dt)
        {
            var t = Time_;
            var k = t / FallTime;
            drift += new Vector3(20, 60, 160) * dt;
            rock.To(Vector3.zero, 2, 0.4f, dt);
            heli.SetPositionAndRotation(heli.position + drift * dt, Quaternion.Slerp(heli.rotation, Quaternion.Euler(9, 60, 6), dt * 0.7f));
            Boss(Booted + t, dt);

            var end = landing + Vector3.up * 14;
            if (Now == Part.Falling)
            {
                var next = Vector3.LerpUnclamped(felt, end, k * k * (3 - 2 * k)) + Movement.Flat(shoved) * (t * (1 - k) * (1 - k));
                next.y = felt.y + shoved.y * t - pull * t * t / 2;
                going = (next - at) / dt;
                at = next;
                // Slow enough at the start to see his face.
                Time.timeScale = Mathf.Lerp(0.3f, 1, Mathf.SmoothStep(0, 1, (t - 0.12f) / 0.4f));
            }
            else
            {
                at += going * dt;
                Time.timeScale = Mathf.Lerp(0.16f, 1, Mathf.SmoothStep(0, 1, (t - FallTime - 0.05f) / 0.12f));
            }

            var over = Mathf.SmoothStep(0, 1, (t - Turns) / (Lands - Turns));
            var ahead = Mathf.SmoothStep(0, 1, (t + 0.14f - Turns) / (Lands - Turns));
            var watching = Quaternion.LookRotation((heli.position - at).normalized, backwards);
            Quaternion Over(float by) => Quaternion.Slerp(watching, Quaternion.LookRotation(Vector3.up, backwards), by) * Quaternion.Euler(-180 * by, 0, 24 * Mathf.Sin(Mathf.PI * by));
            var settle = 1 - over;
            facing.To(Over(over) * Quaternion.Euler(-14 * settle, 9 * Mathf.Sin(t * 2.3f) * (0.4f + settle), 12 * Mathf.Sin(t * 1.7f)), 8, 0.55f, dt);
            looking.To(over > 0.96f ? Quaternion.LookRotation(landing + Vector3.down * Depth - Eye(), -backwards) * Quaternion.Euler(0, 0, 9 * Mathf.Sin(t * 2.6f)) : Over(ahead) * Quaternion.Euler(0, 0, 9 * Mathf.Sin(t * 2.6f)), 11, 0.7f, dt);

            // Arms: after the helicopter, then anywhere, then in front of your face.
            var bracing = t > FallTime - 0.55f;
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                var mill = new Vector3(Mathf.Sin(t * 8.3f + 2 * i), Mathf.Cos(t * 7.1f + 2.4f * i), Mathf.Sin(t * 6.4f + i));
                var want = bracing ? new Vector3(-s * 3f, 4.5f + 2.5f * i, 15.5f) + 0.7f * mill
                    : over < 0.08f ? new Vector3(s * 4, 9.5f, 15.5f) + 3 * mill
                    : new Vector3(s * 13, 8, 9) + 5 * mill;
                var from = bracing ? Vector3.zero : Shoulder(i);
                wrists[i].To(from + facing.at * want, bracing ? 13 : 8, 0.55f, dt);
            }
            Fingers(dt);
            var run = Mathf.Sin(t * 9);
            legs.To(over < 0.5f ? new(72 + 20 * run, 58 - 20 * run, 10) : new(18 + 20 * run, 10 - 20 * run, 14), 7, 0.45f, dt);

            Eyes = (Eye(), looking.at);
            foreach (var (piece, speed, spin) in shards)
            {
                piece.position += speed * dt;
                piece.Rotate(spin * dt, Space.World);
            }
            if (Now == Part.Falling && t >= FallTime)
            {
                Now = Part.Through;
                Break();
            }
            if (at.y > landing.y - Depth + 40) return;
            Now = Part.Over;
            Time.timeScale = 1;
            if (Game.I) Game.I.Dark = 1;
            foreach (var name in new[] { "Boom", "Clobber", "Clank", "Thud" }) Noise(name);
            blades.Stop();
            wind.Stop();
        }

        /// Every pane of it at once.
        void Break()
        {
            Hurt(1.4f);
            Noise("Clank");
            Noise("Brass");
            Noise("Shell");
            var mesh = new Mesh { vertices = new Vector3[] { new(-0.5f, -0.3f, 0), new(0.1f, 0.7f, 0), new(0.45f, -0.4f, 0) }, triangles = new[] { 0, 1, 2, 2, 1, 0 }, uv = new Vector2[3] };
            var looks = new Material[3];
            for (var i = 0; i < 3; i++)
            {
                looks[i] = new Material(Kit.I.black);
                looks[i].SetColor("_BaseColor", new Color(0.5f, 0.6f, 0.68f) * (0.35f + 0.5f * i));
            }
            shards = new (Transform, Vector3, Vector3)[170];
            for (var i = 0; i < shards.Length; i++)
            {
                var piece = new GameObject("Shard").transform;
                piece.SetParent(transform, false);
                piece.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
                piece.gameObject.AddComponent<MeshRenderer>().sharedMaterial = looks[i % 3];
                var out_ = Random.insideUnitCircle;
                piece.SetPositionAndRotation(landing + new Vector3(out_.x * 150, Random.Range(-110, 4f), out_.y * 150), Random.rotation);
                piece.localScale = new Vector3(Random.Range(2, 11f), Random.Range(3, 17f), 1);
                shards[i] = (piece, going * Random.Range(0.55f, 1.02f) + new Vector3(out_.x, 0, out_.y) * Random.Range(60, 420f), Random.insideUnitSphere * 900);
            }
        }

        /// The bones, from all that.
        void Show()
        {
            // Him.
            var front = heli.rotation * Quaternion.Euler(0, 90, 0);
            Quaternion Bent(float share) => front * Quaternion.Euler(lean.at * share);
            him["Hips"].position = heli.TransformPoint(hips.at);
            him.Turn("Hips", Bent(0.3f));
            him.Turn("Spine", Bent(0.65f));
            him.Turn("Chest", Bent(1));
            him.Turn("Head", glance.at);
            foreach (var (side, foot, lifted) in new[] { ("L", left.at, Time_ > 6 || Now != Part.Hanging), ("R", right.at, Time_ < 6 && Now == Part.Hanging) })
                him.Reach("Thigh" + side, "Shin" + side, "Foot" + side, heli.TransformPoint(foot), front * new Vector3(side == "L" ? -0.35f : 0.35f, 0.2f, 1), front * Quaternion.Euler(lifted ? -toes.at.x : 0, side == "L" ? -8 : 8, 0));

            var turn = facing.at;
            Pose(you, at, turn, legs.at, Now == Part.Hanging ? 1 : 2.6f, Time_);
            var hold = Hold();
            for (var i = 0; i < 2; i++)
            {
                var (side, s) = i == 0 ? ("L", -1) : ("R", 1);
                var there = at + wrists[i].at;
                var rest = you.Rest("Hand" + side) - you.Rest("Arm" + side);
                // Let go of, a hand carries on the way its arm was going.
                var loose = Quaternion.FromToRotation(turn * rest, there - you["Arm" + side].position) * turn;
                var hand = holding[i] ? hold : Now == Part.Hanging && Time_ < Stamped ? Quaternion.Slerp(loose, hold, Time_ / Caught) : loose;
                Arm(you, i, there, turn * new Vector3(s * 0.9f, -0.5f, 0.35f), hand, f => open[i, f]);
            }
        }

        /// You, from the shoulders down, hanging from `at`, the middle of them. `legs`: how far each thigh's up, and how far
        /// over they are together. `blown`: how much your coat flaps.
        public static void Pose(Rig you, Vector3 at, Quaternion turn, Vector3 legs, float blown, float t)
        {
            var bend = Mathf.Clamp(0.22f * (legs.x + legs.y), -14, 26);
            you.body.SetPositionAndRotation(at - turn * new Vector3(0, you.Rest("ArmL").y, 0), turn);
            you.Turn("Hips", turn * Quaternion.Euler(-bend, 0, legs.z));
            you.Turn("Spine", turn * Quaternion.Euler(-bend * 0.5f, 0, legs.z * 0.5f));
            you.Turn("Chest", turn);
            you["Hips"].position += at - (you["ArmL"].position + you["ArmR"].position) / 2;
            foreach (var (side, lift, s) in new[] { ("L", legs.x, -1), ("R", legs.y, 1) })
            {
                var thigh = turn * Quaternion.Euler(-lift, 0, legs.z + s * 5);
                var shin = thigh * Quaternion.Euler(Mathf.Max(6, 16 + 0.75f * lift), 0, 0);
                you.Turn("Thigh" + side, thigh);
                you.Turn("Shin" + side, shin);
                you.Turn("Foot" + side, shin * Quaternion.Euler(24, 0, 0));
                float Flap(float speed) => blown * (7 * Mathf.Sin(t * speed + 2 * s) + 4 * Mathf.Sin(t * speed * 1.7f + s));
                you.Turn("TailF" + side, turn * Quaternion.Euler(-0.7f * Mathf.Max(0, lift) + Flap(11) - 4, 0, legs.z + s * 6 * blown));
                you.Turn("TailB" + side, turn * Quaternion.Euler(12 * blown + Flap(13), 0, legs.z + s * 5 * blown));
            }
        }

        /// And one of your arms: which way its elbow goes, and how far each finger's opened from round a bar.
        public static void Arm(Rig you, int i, Vector3 there, Vector3 bend, Quaternion hand, System.Func<int, float> open)
        {
            var side = i == 0 ? "L" : "R";
            you.Reach("Arm" + side, "Fore" + side, "Hand" + side, there, bend, hand);
            for (var f = 0; f < 5; f++)
                for (var j = 0; j < 3; j++)
                    you.Turn($"Finger{side}{f}{j}", hand * Quaternion.Euler((f == 4 ? 26 : -46) * (j + 1) * open(f), 0, 0));
        }

        void OnDisable()
        {
            if (Time.timeScale > 0) Time.timeScale = 1;
        }
    }
}
