using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Inconspicuous Man, on holiday, on a roof. Go up to him and he puts his fists up. Nothing you do to him makes any
    /// difference, except to his breathing. Then he hits you, once, and you wake up in a bin with a machete.
    /// Like Getaway, nothing goes straight from one pose to the next: the scene says where everything's trying to get to.
    public class Rooftop : MonoBehaviour
    {
        public enum Part { Waiting, Rising, Boxing, Tired, Flying, Dark, Lying, Over }
        /// How near you get before he turns round, how far apart you stand, and how long that takes.
        const float Near = 150, Apart = 41, Rise = 1.5f;
        /// How many he lets you have, and how long he'll wait for the next one.
        public const int Most = 22;
        const float Patience = 14;
        /// When his fist starts forward, and when it gets there if nothing's stopped it sooner.
        const float Thrown = 2.3f, Lands = 3.1f;
        const float Gravity = 520, FlyTime = 1.9f, DarkFor = 2, Awake = 7.4f;
        const string Name = "INCONSPICUOUS MAN";

        /// The edge you go off, where you stand to be hit, where he stands to do it, and where you come down.
        static readonly Vector3 Edge = V(Levels.RoofX, Levels.RoofHigh + 1, Levels.BinZ), Mark = Edge + Vector3.left * 26, Him = Mark + Vector3.left * Apart, Bin = V(Levels.BinX, 0, Levels.BinZ);
        /// What he leaves you, and where you climb out.
        public static readonly Vector3 Left = Bin + Vector3.forward * 95, Out = Bin + Vector3.forward * 190 + Vector3.up;
        /// He faces the view until you turn up; then the two of you face each other.
        static readonly Quaternion Away = Quaternion.Euler(0, -90, 0), Back = Quaternion.Euler(0, 90, 0);
        /// Where each punch goes, from the middle of his head or his chest, and how far round it comes from.
        static readonly (string bone, Vector3 at, float round)[] Places =
        {
            ("Head", new(-2, 3, 8), 0), ("Head", new(2, 2, 8), 0), ("Chest", new(-3, -9, 10), 3), ("Head", new(5, 3, 6), 11), ("Head", new(0, 4, 8), 0), ("Chest", new(3, -11, 10), 4),
        };

        public Part Now { get; private set; }
        public (Vector3 at, Quaternion turn)? Eyes { get; private set; }
        /// You have to squint to make him out from down there.
        public float? Lens => Now == Part.Lying ? 34 : null;
        public float Hush { get; private set; }
        public int Hits { get; private set; }
        /// How far one of your arms is having to go.
        public float Stretch(int i) => (wrists[i].at - (i == 0 ? Vector3.left : Vector3.right) * 7.2f).magnitude;
        /// Whose turn it is to be looked at, and what you might like to know.
        public string Bar => Now is Part.Boxing or Part.Tired ? Name : null;
        public string Line => Now != Part.Boxing ? null : Hits == 0 ? "[LEFT MOUSE] HIT HIM" : Hits is > 6 and < 11 ? "HE DOESN'T SEEM TO MIND" : Hits > 15 ? "YOU'RE GETTING TIRED" : null;

        float since, rested;
        Rig him, you;
        AudioSource mouth;
        AudioClip[] calm, bad;
        int breaths;
        ParticleSystem drips;
        Light glow;
        float untilDrip;

        // Him: which way he's facing, his fists from his shoulders, how he leans, and what your punches do to him.
        Swing facing;
        readonly Pull[] fists = new Pull[2];
        Pull lean, nudge;
        Quaternion[] knuckles;
        // You, as in Getaway.
        Vector3 at, going;
        Swing turn, looking;
        readonly Pull[] wrists = new Pull[2];
        readonly Swing[] hands = new Swing[2];
        Pull weight, legs;
        /// The punch you're throwing: how far into it you are, with which hand, and at what.
        float swing = 9;
        int punches;
        bool landed = true, asked;
        Vector3 startedAt;
        Quaternion startedLook;

        /// How much of it you've used up, 0..1.
        float Spent => Mathf.Clamp01((float)Hits / Most);
        /// Every punch takes longer than the last.
        public static float Pace(int hits) => Mathf.Lerp(1, 2.1f, (float)hits / Most);

        public static Rooftop Begin(Transform root)
        {
            var scene = new GameObject("Rooftop").AddComponent<Rooftop>();
            scene.transform.SetParent(root.Find("Town"), false);
            scene.Set();
            // You've been. He's gone home.
            if (Game.I && Game.I.Taken.Contains(Left)) scene.Leave();
            return scene;
        }

        void Set()
        {
            him = new Rig(Instantiate(Kit.I.Prop("Stranger"), transform).transform);
            you = new Rig(Instantiate(Kit.I.Prop("Dangling"), transform).transform);
            you.body.gameObject.SetActive(false);
            knuckles = new[] { him["HandL"].localRotation, him["HandR"].localRotation };
            facing.at = Away;
            for (var i = 0; i < 2; i++) fists[i].at = Hang(i);
            mouth = him["Head"].gameObject.AddComponent<AudioSource>();
            (mouth.spatialBlend, mouth.rolloffMode, mouth.minDistance, mouth.maxDistance, mouth.dopplerLevel) = (0.9f, AudioRolloffMode.Linear, 160, 1300, 0);
            AudioClip[] Takes(string name) => System.Array.FindAll(Kit.I.sounds, s => s.name.StartsWith(name));
            (calm, bad) = (Takes("Wheeze"), Takes("Gasp"));
            drips = Fx.I ? Fx.I.Particles("Drips", Kit.I.rain, 1, 1, 1, 0.3f, true) : null;
            glow = new GameObject("Glow").AddComponent<Light>();
            glow.transform.SetParent(transform, false);
            glow.transform.position = Mark + new Vector3(10, 118, 64);
            (glow.color, glow.range, glow.intensity) = (new(1, 0.86f, 0.66f), 420, Fx.Bright(1.5f));
            Show();
        }

        /// How far he reaches without trying, and how a hand hangs when he isn't doing anything with it.
        float Reach => (him.Rest("HandL") - him.Rest("ArmL")).magnitude;
        Vector3 Hang(int i) => new Vector3(i == 0 ? -0.3f : 0.3f, -1.1f, 0.12f) * Reach;

        void Go(Part part) => (Now, since) = (part, 0);

        void Leave()
        {
            Go(Part.Over);
            Eyes = null;
            Hush = 0;
            mouth.Stop();
            him.body.gameObject.SetActive(false);
            you.body.gameObject.SetActive(false);
        }

        // ---- the game's turn ----

        public void Tick(float dt)
        {
            var player = Game.I.Player;
            var far = (player.State.position - Him).magnitude;
            Hush = Mathf.MoveTowards(Hush, Now == Part.Over ? 0 : Eyes != null ? 0.85f : 0.7f * (1 - Mathf.InverseLerp(200, 900, far)), dt);
            if (GameInput.Pressed(Act.Fire)) Punch();
            if (Now != Part.Waiting || far > Near) return;
            var (eye, look) = (player.Eye.position, player.Eye.rotation);
            player.Place(Mark, -Mathf.PI / 2);
            Meet(eye, look);
        }

        public void Punch() => asked |= Now == Part.Boxing;

        /// You've come up to him. From wherever your eyes are.
        public void Meet(Vector3 eye, Quaternion look)
        {
            (startedAt, startedLook) = (eye, look);
            Go(Part.Rising);
            at = Stand;
            turn.at = Away;
            looking.at = startedLook;
            for (var i = 0; i < 2; i++)
            {
                wrists[i].at = new(i == 0 ? -9 : 9, -16, 6);
                hands[i].at = turn.at * Quaternion.Euler(160, 0, 0);
            }
            you.body.gameObject.SetActive(true);
            Noise("Take", 0.6f);
        }

        /// Dev: up on the roof, a few steps off, or with so many punches behind you.
        public void Visit(int hits)
        {
            if (hits > 0) Hits = hits;
            else Game.I.Player.Place(Mark + Vector3.forward * 320, Mathf.PI);
        }

        void Update()
        {
            if (Now == Part.Over)
            {
                since += Time.deltaTime;
                if (Game.I && since < 1.2f) Game.I.Dark = Mathf.Clamp01(1 - since);
                return;
            }
            if (!Game.I || Game.I.Playing) Move(Time.deltaTime);
        }

        /// Everything that's moving, a hundred and twentieth of a second at a time.
        public void Move(float dt)
        {
            Breathe();
            for (var left = dt; left > 0 && Now != Part.Over; left -= 1 / 120f) Step(Mathf.Min(left, 1 / 120f));
            if (Now == Part.Over) return;
            Show();
            Drip(dt);
        }

        /// In, and out. The more you hit him the worse it gets, until he holds it.
        void Breathe()
        {
            mouth.volume = Settings.Loudness("Wheeze");
            if (Now >= Part.Dark || (Now == Part.Tired && since > 0.5f)) mouth.volume = Mathf.Max(0, mouth.volume * (1 - (since - 0.5f) * 3) * (Now == Part.Tired ? 1 : 0));
            else if (!mouth.isPlaying && calm.Length > 0 && mouth.isActiveAndEnabled)
            {
                var takes = Hits > Most / 3 ? bad : calm;
                mouth.clip = takes[breaths++ % takes.Length];
                mouth.pitch = Mathf.Lerp(1, 1.3f, Spent);
                mouth.Play();
            }
        }

        /// How full his chest is.
        float Lungs()
        {
            if (!mouth.clip || !mouth.isPlaying) return Now == Part.Tired ? 1 : 0;
            var k = mouth.time / mouth.clip.length;
            return k < 0.42f ? Mathf.SmoothStep(0, 1, k / 0.4f) : 1 - Mathf.SmoothStep(0, 1, (k - 0.46f) / 0.5f);
        }

        Vector3 Stand => Mark + Vector3.up * (you.Rest("ArmL").y - 1.5f);

        void Step(float dt)
        {
            since += dt;
            switch (Now)
            {
                case Part.Rising:
                    if (since > Rise) Go(Part.Boxing);
                    break;
                case Part.Boxing:
                    rested = Hits + (landed ? 0 : 1) > 0 || asked ? 0 : rested + dt;
                    swing += dt / Pace(Hits);
                    if (swing > 0.36f && landed && (Hits >= Most || since > Patience)) Go(Part.Tired);
                    else if (asked && swing > 0.36f)
                    {
                        (asked, landed, swing) = (false, false, 0);
                        punches++;
                        since = 0;
                        Noise("Swish", 0.8f);
                    }
                    break;
                case Part.Tired:
                    var fist = him["HandR"].position;
                    if (since < Thrown + 0.15f || ((fist - Eye()).magnitude > 13 && since < Lands)) break;
                    Hit();
                    break;
                case Part.Flying:
                    Fly(dt);
                    break;
                case Part.Dark:
                    if (Game.I) Game.I.Dark = 1;
                    if (since < DarkFor) break;
                    Go(Part.Lying);
                    him.body.gameObject.SetActive(true);
                    facing.at = Back;
                    glow.transform.position = Edge + new Vector3(70, 10, 40); // or all you'd see is a hat
                    break;
                case Part.Lying:
                    Lie();
                    break;
            }
            if (Now is Part.Dark or Part.Over) return;
            Pose(dt);
            if (Now is Part.Rising or Part.Boxing or Part.Tired) Box(dt);
        }

        // ---- him ----

        void Pose(float dt)
        {
            var up = Now is Part.Rising or Part.Boxing or Part.Tired or Part.Flying;
            facing.To(Now == Part.Waiting ? Away : Back, 4.2f, 0.9f, dt);
            nudge.To(Vector3.zero, 26, 0.5f, dt);
            var lungs = Lungs();
            var heave = Mathf.Lerp(1, 2.6f, Spent) * lungs;
            var leaning = Now == Part.Lying ? new Vector3(30, 0, 0) : up ? new Vector3(5 - 3 * heave, 10, 0) : new Vector3(-2.2f * heave, 0, 0);
            var quick = 6f;
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                var want = Hang(i) + Vector3.up * (0.7f * heave);
                var pull = 5f;
                // One a bit in front of the other, thumbs up, like somebody in an old photograph.
                if (up) want = new Vector3(-s * 0.16f, 0.1f + 0.03f * heave, i == 0 ? 0.66f : 0.5f) * Reach;
                if (Now is Part.Tired or Part.Flying && i == 1)
                {
                    if (Now == Part.Tired && since < Thrown) (want, pull, leaning, quick) = (new Vector3(0.3f, 0.2f, -0.12f) * Reach, 2.6f, new(-6, 34, 4), 2.6f);
                    else
                    {
                        // Lazily. It's still got all of him behind it.
                        var from = him["ArmR"].position;
                        var to = Now == Part.Tired ? Quaternion.Inverse(facing.at) * (Eye() + looking.at * new Vector3(0, -1, 5) - from) : new Vector3(-0.16f, 0.12f, 0.97f) * Reach;
                        (want, pull, leaning, quick) = (to, 6.5f, new(13, -30, -3), 6);
                    }
                }
                // Hello.
                if (Now == Part.Lying && i == 1 && since is > 1.7f and < 4.3f) want = new Vector3(0.35f + 0.22f * Mathf.Sin(since * 7), 0.86f, 0.25f) * Reach;
                fists[i].To(want, pull, 0.75f, dt);
            }
            lean.To(leaning, quick, 0.8f, dt);
        }

        void Show()
        {
            var feet = Now == Part.Lying ? Edge + Vector3.left * 5 : Him;
            var front = facing.at;
            Quaternion Bent(float share) => front * Quaternion.Euler(lean.at * share);
            him.body.SetPositionAndRotation(feet + Vector3.down, front);
            var low = Now is Part.Waiting or Part.Lying ? 0 : 1.6f;
            him["Hips"].position = him.body.TransformPoint(him.Rest("Hips") + new Vector3(0, -low, Now == Part.Lying ? -4 : 0));
            him.Turn("Hips", Bent(0.25f));
            him.Turn("Spine", Bent(0.6f));
            him.Turn("Chest", Bent(1));
            him.Turn("Head", front * Quaternion.Euler(Now == Part.Lying ? 42 : Now == Part.Waiting ? 4 : 10, 0, 0) * Quaternion.Euler(nudge.at));
            for (var i = 0; i < 2; i++)
            {
                var (side, s) = i == 0 ? ("L", -1) : ("R", 1);
                var foot = him.Rest("Foot" + side) + new Vector3(s * low, 0, -s * 3 * low);
                him.Reach("Thigh" + side, "Shin" + side, "Foot" + side, him.body.TransformPoint(foot), front * new Vector3(s * 0.2f, 0, 1), front * Quaternion.Euler(0, s * 6 * low, 0));
                var hanging = Now == Part.Waiting || (Now == Part.Lying && i == 0);
                var there = him["Arm" + side].position + front * fists[i].at;
                him.Reach("Arm" + side, "Fore" + side, "Hand" + side, there, front * (hanging ? new Vector3(s * 0.5f, 0, -1) : new Vector3(s * 0.75f, -1, -0.1f)), front);
                him["Hand" + side].localRotation = knuckles[i];
            }
            if (Now is not (Part.Rising or Part.Boxing or Part.Tired or Part.Flying)) return;
            var t = Time.time;
            Getaway.Pose(you, at, turn.at, legs.at, Now == Part.Flying ? 2.6f : 0.25f, t);
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                var tight = Now == Part.Flying ? 0.5f + 0.12f * Mathf.Sin(t * 7) : -0.75f; // all the way shut
                Getaway.Arm(you, i, at + turn.at * wrists[i].at, turn.at * new Vector3(s * 0.8f, -1, -0.2f), hands[i].at, _ => tight);
            }
            Eyes = Now == Part.Rising ? (Vector3.Lerp(startedAt, Eye(), Mathf.SmoothStep(0, 1, since / 0.8f)), looking.at) : (Eye(), looking.at);
        }

        /// He's wringing wet. Nobody's asked.
        void Drip(float dt)
        {
            if (!drips || Now is Part.Dark or Part.Lying || (untilDrip -= dt) > 0) return;
            untilDrip = 0.14f;
            var from = Random.value < 0.5f ? him["Head"].position + new Vector3(Random.Range(-10, 10f), 7, Random.Range(-10, 10f)) : him[Random.value < 0.5f ? "HandL" : "HandR"].position + Vector3.down * 3;
            Fx.Emit(drips, from, Vector3.down * 60, 0.3f, 0.45f, Color.white);
        }

        // ---- you ----

        Vector3 Eye() => at + turn.at * new Vector3(0, 6.5f, 0.2f) + looking.at * new Vector3(0, 2.8f, 3);

        void Box(float dt)
        {
            var spent = Now == Part.Tired ? 1 : Spent;
            var (bone, spot, round) = Places[(punches + Places.Length - 1) % Places.Length];
            var with = (punches + 1) % 2; // the left first
            var s = with == 0 ? -1 : 1;
            var throwing = Now == Part.Boxing && swing < 0.3f;
            var back = swing < 0.1f;
            var target = him[bone].position + facing.at * spot;
            // Off your back foot and round, and your arm after that.
            var push = !throwing ? 0 : back ? -2.5f : 12;
            weight.To(new(0, throwing && !back && bone == "Chest" ? -5 : 0, push), throwing ? 20 / Pace(Hits) : 8, 0.7f, dt);
            var tired = Mathf.Sin(Time.time * Mathf.Lerp(2.2f, 6.5f, spent)) * Mathf.Lerp(0.25f, 1.3f, spent);
            at = Stand + Away * weight.at + Vector3.up * tired;
            going = Vector3.zero;
            turn.To(Away * Quaternion.Euler(3 + 5 * spent, throwing ? s * (back ? 14 : -19) : 6, 0), throwing ? 22 / Pace(Hits) : 9, 0.7f, dt);
            legs.To(Vector3.zero, 8, 1, dt);

            var see = Now == Part.Tired && since > Thrown * 0.55f ? Vector3.Lerp(him["Head"].position, him["HandR"].position, 0.6f) : him["Head"].position + Vector3.down * 4;
            looking.To(Quaternion.LookRotation(see - Eye(), Vector3.up) * Quaternion.Euler(0, 0, throwing && !back ? s * 3.5f : 0), Now == Part.Rising ? 7 : 12, 0.85f, dt);

            for (var i = 0; i < 2; i++)
            {
                var side = i == 0 ? -1 : 1;
                // Up by your chin, and lower every time.
                var want = new Vector3(side * 6.2f, 1.5f - 5 * spent + (i == 0 ? 1 : 0), i == 0 ? 15 : 12.5f);
                if (Now == Part.Tired) want = new Vector3(side * 8, -11, 11);
                var palm = Quaternion.LookRotation(new Vector3(-side * 0.2f, -1, 0.3f), new Vector3(-side * 0.35f, 0.3f, 1));
                float quick = 12, stiff = 0.65f;
                if (throwing && i == with)
                {
                    if (back) (want, quick) = (new Vector3(side * (8 + round), -3 + spot.y * 0.2f, 5), 26);
                    else
                    {
                        var way = Quaternion.Inverse(turn.at) * (target - at);
                        // A hook comes round the side; everything else is straight.
                        want = way - way.normalized * 5.5f + Vector3.right * (side * round * Mathf.Clamp01(1 - (swing - 0.1f) / 0.08f));
                        palm = Quaternion.LookRotation(round > 5 ? new Vector3(-side, -0.6f, 0) : Vector3.down, round > 5 ? new Vector3(-side * 0.8f, 0, 1) : way);
                        quick = 48;
                        stiff = 0.85f;
                    }
                }
                var from = Vector3.right * (side * 7.2f);
                want = from + Vector3.ClampMagnitude(want - from, 24);
                wrists[i].To(want, quick / (throwing ? Pace(Hits) : 1), stiff, dt);
                hands[i].To(turn.at * palm, throwing && i == with ? 40 : 14, 0.8f, dt);
                if (!landed && !back && i == with && ((wrists[i].at - want).magnitude < 2.2f || swing > 0.26f)) Land(target, s, bone == "Head");
            }
        }

        /// It lands, all right.
        void Land(Vector3 where, int s, bool face)
        {
            landed = true;
            Hits++;
            if (face) nudge.going += new Vector3(-60, -s * 90, s * 30);
            Noise(face ? "Hit" : "Clobber", 0.9f);
            if (Game.I) Game.I.Player.Shake(0.45f);
            if (!drips) return;
            for (var i = 0; i < 9; i++) Fx.Emit(drips, where, facing.at * new Vector3(Random.Range(-1, 1f), Random.Range(0, 1.2f), Random.Range(0.1f, 0.8f)) * Random.Range(40, 130), 0.3f, 0.3f, Color.white);
        }

        /// Once.
        void Hit()
        {
            Go(Part.Flying);
            Noise("Boom", 0.9f);
            Noise("Clobber");
            Noise("Hurt");
            Noise("Whoosh");
            if (Game.I)
            {
                Game.I.Health.flash = 0.9f;
                Game.I.Player.Shake(1.8f);
            }
            var fall = Bin + Vector3.up * 70 + Vector3.left * 30 - at;
            going = new(fall.x / FlyTime, (fall.y + Gravity * FlyTime * FlyTime / 2) / FlyTime, fall.z / FlyTime);
            turn.going += Vector3.forward * -5; // over backwards
            looking.going += new Vector3(1, 0, -3.5f);
            for (var i = 0; i < 2; i++) wrists[i].going += new Vector3(0, 40, 130);
        }

        /// On your back, watching him get smaller.
        void Fly(float dt)
        {
            Time.timeScale = Mathf.Lerp(0.22f, 1, Mathf.SmoothStep(0, 1, (since - 0.1f) / 0.35f));
            going += Vector3.down * (Gravity * dt);
            at += going * dt;
            var over = Mathf.SmoothStep(0, 1, since / 0.9f);
            turn.To(Quaternion.LookRotation(Vector3.Slerp(Vector3.left, new Vector3(-0.35f, 1, 0), over), Vector3.Slerp(Vector3.up, new Vector3(1, 0.35f, 0), over)) * Quaternion.Euler(0, 8 * Mathf.Sin(since * 2.6f), 13 * Mathf.Sin(since * 2)), 7, 0.55f, dt);
            looking.To(Quaternion.LookRotation(him["Head"].position - Eye(), Vector3.up) * Quaternion.Euler(0, 0, 9 * Mathf.Sin(since * 3)), 9, 0.6f, dt);
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                var mill = new Vector3(Mathf.Sin(since * 8.3f + 2 * i), Mathf.Cos(since * 7.1f + 2.4f * i), Mathf.Sin(since * 6.4f + i));
                wrists[i].To(new Vector3(s * 7, 6, 15) + 3.5f * mill, 9, 0.55f, dt);
                hands[i].To(turn.at * Quaternion.Euler(28 + 12 * mill.x, 0, -s * 14), 9, 0.6f, dt);
            }
            var run = Mathf.Sin(since * 9);
            legs.To(new(66 + 20 * run, 50 - 20 * run, 8), 6, 0.45f, dt);
            if (at.y > Bin.y + 72) return;
            Go(Part.Dark);
            Time.timeScale = 1;
            if (Game.I) Game.I.Dark = 1;
            foreach (var name in new[] { "Boom", "Clank", "Clobber", "Thud", "Squelch" }) Noise(name);
            you.body.gameObject.SetActive(false);
            him.body.gameObject.SetActive(false);
        }

        /// In with the bags. He's looking over the edge; then you blink, and he isn't.
        void Lie()
        {
            var from = Bin + new Vector3(-34, 90, 22);
            var up = Quaternion.LookRotation(Edge + Vector3.up * 34 - from, Vector3.up);
            Eyes = (from, up * Quaternion.Euler(1.6f * Mathf.Sin(since * 1.1f), 1.3f * Mathf.Sin(since * 0.7f), 5 * Mathf.Sin(since * 0.6f)));
            if (since > 5.1f && him.body.gameObject.activeSelf) him.body.gameObject.SetActive(false);
            // Lids: a peek, then open, a long blink, and up you get.
            float Lid(float shuts, float opens) => Mathf.Max(1 - Mathf.SmoothStep(0, 1, (since - opens) / 0.5f), 0) * Mathf.SmoothStep(0, 1, (since - shuts) / 0.35f);
            var dark = Mathf.Max(Mathf.Max(Lid(-1, 0.1f) * 0.9f, Lid(0.75f, 1.1f)), Mathf.Max(Lid(4.7f, 5.3f), Mathf.SmoothStep(0, 1, (since - Awake + 0.5f) / 0.5f)));
            if (Game.I) Game.I.Dark = dark;
            if (since < Awake) return;
            Leave();
            if (!Game.I) return;
            Game.I.Dark = 1;
            Found.Put(WeaponKind.Knife, Left, "Machete");
            Game.I.Player.Place(Out, Mathf.PI, -0.3f);
            Sfx.Play("Clank", 0.6f);
            Sfx.Play("Land");
        }

        // The tests run it with no game round it.
        static void Noise(string name, float loud = 1) { if (Game.I) Sfx.Play(name, loud); }

        void OnDisable()
        {
            if (Time.timeScale > 0) Time.timeScale = 1;
        }
    }
}
