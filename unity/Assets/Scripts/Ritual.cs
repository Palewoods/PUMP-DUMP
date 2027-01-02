using UnityEngine;

namespace PumpDump
{
    /// How it starts, out of your own eyes: dead on an altar in the woods, then not. You pull the knife out of your own
    /// chest, it takes your heart with it, and you've got to get that going again before you can get up.
    public class Ritual : MonoBehaviour
    {
        public enum Part { Dark, Look, Pull, Heart, Rise }

        const float Wakes = 11.6f, Looks = 6.4f, Stands = 1.5f;
        const int Tugs = 3;
        /// Lying back, propped up to see your own chest, and the lens for both.
        static readonly Vector3 Flat = new(0, 47, -187), Propped = new(0, 63, -192);
        const float Up = -27, Down = 33;
        public const float Lens = 64;
        /// Where the knife went in, from your heels, lying down: across, along and up.
        static readonly Vector3 Wound = new(-2.4f, 51.5f, 3.6f), Heels = new(0, 39.5f, -119);

        /// Everything anybody says: when, from the start of which part.
        static readonly (Part part, float at, string words)[] Script =
        {
            (Part.Dark, 0.6f, "WE GIVE THIS LIFE TO THE COMPANY"), (Part.Dark, 3.4f, "AND THE COMPANY THANKS US FOR OUR TIME"),
            (Part.Dark, 6.6f, "HE'S STOPPED MOVING. IS THAT RIGHT?"), (Part.Dark, 8.8f, "THAT'S RIGHT. THANK YOU, EVERYBODY. COFFEE'S ON THE TABLE"),
            (Part.Look, 1.5f, "MR. MORROW? HIS EYES ARE OPEN"), (Part.Look, 3.9f, "THEY DO THAT"),
            (Part.Heart, 0.7f, "HE'S UP. THE PAMPHLET DIDN'T SAY UP"), (Part.Heart, 3.3f, "SOMEBODY DEAL WITH THAT. I HAVE A NINE O'CLOCK"),
            (Part.Heart, 7.5f, "IS THIS STILL THE CEREMONY?"), (Part.Heart, 13, "SHOULD WE CLAP?"),
        };
        /// A heart giving up.
        static readonly float[] Beats = { 0.4f, 1.4f, 2.6f, 4.2f, 6.2f };

        public Part Now { get; private set; }
        /// Where your eyes are, for the camera.
        public Vector3 At { get; private set; } = Flat;
        public Quaternion Turn { get; private set; } = Quaternion.Euler(Up, 0, 0);

        float time, tugged = 9, gripped = -1, full;
        int tugs;
        Transform body, knife, fist, arm;
        Actor morrow;
        AudioSource chant;

        public static Ritual Begin()
        {
            var ritual = new GameObject("Ritual").AddComponent<Ritual>();
            var kit = Kit.I;
            ritual.body = Instantiate(kit.Prop("Laid"), ritual.transform).transform;
            ritual.body.SetPositionAndRotation(Heels, Quaternion.LookRotation(Vector3.up, Vector3.back) * ritual.body.rotation);
            ritual.arm = ritual.body.Find("ArmR");
            ritual.knife = new GameObject("Knife").transform;
            ritual.knife.SetParent(ritual.transform, false);
            var stuck = Instantiate(kit.Prop("Stuck"), ritual.knife);
            // Broadside to your eyes: end on, its guard's only a stick.
            stuck.transform.Find("Blade").RotateAround(ritual.knife.TransformPoint(0, -1.85f, 0), ritual.knife.forward, 75);
            ritual.fist = stuck.transform.Find("Fist");
            ritual.fist.gameObject.SetActive(false);
            ritual.morrow = Instantiate(kit.morrow, new Vector3(16, 0, -84), Quaternion.Euler(0, 184, 0), ritual.transform).AddComponent<Actor>();
            (ritual.morrow.crouch, ritual.morrow.aim) = (0.15f, -14);
            ritual.chant = ritual.gameObject.AddComponent<AudioSource>();
            ritual.chant.clip = System.Array.Find(kit.sounds, s => s.name == "Chant");
            ritual.chant.loop = true;
            ritual.chant.volume = 0;
            ritual.chant.Play();
            var heart = Game.I.Heart;
            (heart.blood, heart.held) = (0, false);
            ritual.Pose();
            return ritual;
        }

        void Go(Part part) => (Now, time) = (part, 0);

        /// What you do about it. In step with the game, like everything else you press.
        public void Tick(float dt)
        {
            var game = Game.I;
            if (GameInput.Pressed(Act.Jump))
            {
                End();
                return;
            }
            if (Now == Part.Pull && GameInput.Pressed(Act.Fire) && (gripped < 0 || (gripped > 0.35f && tugged > 0.4f))) Tug();
            if (Now != Part.Heart) return;
            game.Weapons.drawnFor += dt;
            game.TickHeart(dt);
            // Held a moment, to see that it goes by itself.
            full = game.Heart.blood > 0.9f ? full + dt : 0;
            if (full < 0.9f) return;
            game.Heart.held = false;
            Sfx.Play("Rip");
            Go(Part.Rise);
        }

        void Tug()
        {
            var game = Game.I;
            if (gripped < 0)
            {
                gripped = 0;
                arm.gameObject.SetActive(false);
                fist.gameObject.SetActive(true);
                Sfx.Play("Squelch", 0.7f);
                return;
            }
            tugs++;
            tugged = 0;
            var wound = body.position + new Vector3(Wound.x, Wound.z, -Wound.y);
            game.Health.flash = tugs < Tugs ? 0.6f : 1;
            game.Player.Shake(tugs < Tugs ? 0.5f : 1.1f);
            game.Player.Kick(tugs < Tugs ? 0.5f : 1.6f);
            Sfx.Play("Hurt");
            Sfx.Play("Squelch");
            Fx.I.Blood(wound + Vector3.up * 2, new Vector3(0.2f, 1, 0.5f), tugs < Tugs ? 8 : 46);
            if (tugs < Tugs) return;
            Sfx.Play("Rip");
            Sfx.Play("Splat");
            game.Heart.blood = 0;
            Go(Part.Heart);
        }

        void End()
        {
            Destroy(gameObject);
            Game.I.Wake();
        }

        void Update()
        {
            var game = Game.I;
            if (!game.Playing) return;
            var dt = Time.deltaTime;
            var was = time;
            time += dt;
            tugged += dt;
            if (gripped >= 0) gripped += dt;
            bool Passed(float at) => was < at && time >= at;

            foreach (var (part, at, words) in Script)
                if (part == Now && Passed(at)) Hunter.Shout(words, true);
            switch (Now)
            {
                case Part.Dark:
                    for (var i = 0; i < Beats.Length; i++) if (Passed(Beats[i])) Sfx.Play("Heartbeat", 1 - 0.14f * i, 0.02f);
                    if (Passed(9.4f)) Sfx.Play("Applause", 0.8f, 0);
                    if (time < Wakes) break;
                    // It's going again, and nobody's touched it.
                    game.Heart.blood = 1;
                    Sfx.Play("Thud", 0.7f);
                    Go(Part.Look);
                    break;
                case Part.Look when time > Looks: Go(Part.Pull); break;
                case Part.Heart when morrow && time > 4.2f:
                    var out_ = Quaternion.Euler(0, 6, 0);
                    morrow.transform.rotation = Quaternion.RotateTowards(morrow.transform.rotation, out_, 260 * dt);
                    morrow.speed = 120;
                    if (time > 4.8f) morrow.transform.position += out_ * Vector3.forward * (120 * dt);
                    if (morrow.transform.position.z > 900) Destroy(morrow.gameObject);
                    break;
                case Part.Rise when time > Stands: End(); break;
            }
            // They stop when the sacrifice sits up.
            var singing = Now switch { Part.Dark => time < 6.4f ? 1 : 0, _ => 0 };
            chant.volume = Mathf.MoveTowards(chant.volume, singing * 0.8f * Settings.Air.Value, dt * 0.8f);
            Pose();
        }

        void Pose()
        {
            static float Smooth(float t) => Mathf.SmoothStep(0, 1, t);
            // Your eyes: the sky first, then your own chest, then up.
            var looked = Now switch { Part.Dark => 0, Part.Look => Smooth((time - 4.9f) / 1.4f), _ => 1 };
            var sway = new Vector2(Mathf.Sin(Time.time * 0.8f), Mathf.Sin(Time.time * 1.3f));
            // Hauled up a little by each pull, and dropped again.
            var heave = tugged < 0.5f ? Mathf.Sin(Mathf.PI * tugged / 0.5f) : 0;
            var eye = Vector3.Lerp(Flat, Propped, looked) + new Vector3(0.3f * sway.x, 0.4f * sway.y + 1.5f * heave, 0);
            float pitch = Mathf.Lerp(Up, Down, looked) + 0.8f * sway.y - 5 * heave, roll = 1.2f * sway.x + 3 * heave;
            // With your heart in your hand you've the staff to look at too.
            if (Now == Part.Heart) pitch -= 13 * Smooth((time - 0.6f) / 1.6f);
            if (Now == Part.Rise)
            {
                var t = Smooth(time / Stands);
                var stood = Game.I.Level.spawn + Vector3.up * Kit.I.movement.eyeHeight;
                eye = Vector3.Lerp(eye, stood, t) + Vector3.up * (9 * Mathf.Sin(Mathf.PI * t));
                (pitch, roll) = (Mathf.Lerp(pitch - 13, 0, t), Mathf.Lerp(roll, 0, t) + 7 * Mathf.Sin(Mathf.PI * t));
                body.gameObject.SetActive(t < 0.45f);
            }
            At = eye;
            Turn = Quaternion.Euler(pitch, 0, roll);

            // The knife: in until the horns of its guard touch, a little further out with every pull, and then all the way.
            var chest = body.position + new Vector3(Wound.x, Wound.z, -Wound.y);
            var yank = tugged < 0.45f ? 1.6f * Mathf.Sin(Mathf.PI * tugged / 0.45f) : 0;
            var spot = chest + Vector3.up * (4.4f + 1.5f * Mathf.Min(tugs, Tugs - 1) + yank);
            var turn = Quaternion.LookRotation(new Vector3(0.1f, -1, 0.08f), Vector3.forward);
            if (Now is Part.Heart or Part.Rise)
            {
                // Out in one go, up past your face, and down to your side.
                float up = Smooth(tugged / 0.16f), away = Smooth((tugged - 0.3f) / 0.5f);
                spot += Vector3.up * (13 * up) + new Vector3(24, -16, 2) * away;
                turn = Quaternion.Slerp(turn, Quaternion.LookRotation(new Vector3(-0.5f, -0.2f, 0.8f), Vector3.up), 0.7f * away);
                knife.gameObject.SetActive(away < 1);
            }
            else if (gripped >= 0 && tugs == 0) spot += (gripped < 0.35f ? 1 : 0) * 0.25f * Mathf.Sin(gripped * 60) * Vector3.right;
            knife.SetPositionAndRotation(spot, turn);
            fist.localPosition = gripped >= 0 && gripped < 0.3f ? new Vector3(9, -4, 3) * (1 - Smooth(gripped / 0.3f)) : Vector3.zero;
        }

        /// How shut your eyes are, 0..1.
        float Lids => Now switch
        {
            Part.Dark => 1,
            // Open, shut again, then properly.
            Part.Look => time < 0.5f ? 1 - 0.45f * Mathf.SmoothStep(0, 1, time / 0.4f) : time < 0.9f ? Mathf.Lerp(0.55f, 1, (time - 0.5f) / 0.3f) : 1 - Mathf.SmoothStep(0, 1, (time - 0.95f) / 1.1f),
            // Going under, until you do something about it.
            Part.Heart when Game.I.Heart.Flatlined => 0.32f * Mathf.Clamp01(time / 6) + 0.05f * Mathf.Sin(Time.time * 2),
            _ => 0,
        };

        /// Your eyelids, this many pixels shut from above and below.
        public static void Lower(float shut)
        {
            if (shut <= 0) return;
            float wide = Paint.Width, tall = Paint.Height;
            Paint.Fill(0, 0, wide, shut, Color.black);
            Paint.Fill(0, tall - shut, wide, shut, Color.black);
            for (var i = 1; i < 12; i++)
            {
                var soft = new Color(0, 0, 0, 1 - i / 12f);
                Paint.Fill(0, shut + (i - 1) * 3, wide, 3, soft);
                Paint.Fill(0, tall - shut - i * 3, wide, 3, soft);
            }
        }

        public void Draw()
        {
            float wide = Paint.Width, tall = Paint.Height, middle = Mathf.Round(wide / 2), shut = Mathf.Round(tall / 2 * Mathf.Clamp01(Lids));
            if (Now == Part.Look) Paint.Cover("Flatline", 0.8f * (1 - Mathf.Clamp01(time / 5)));
            Lower(shut);
            if (Now == Part.Pull && Mathf.Repeat(Time.time, 0.8f) < 0.55f)
                Paint.Text(gripped < 0 ? $"[{GameInput.Name(Act.Fire)}] TAKE HOLD OF IT" : $"[{GameInput.Name(Act.Fire)}] PULL", middle, Mathf.Round(tall / 2) + 30, "Body", new Color(1, 0.72f, 0.3f), 0.5f, new Color32(14, 9, 10, 230));
            if (Now == Part.Dark && time > 1 || Now == Part.Look) Paint.Text($"[{GameInput.Name(Act.Jump)}] SKIP", wide - 8, tall - 14, "Small", new Color(0.55f, 0.5f, 0.45f, 0.8f), 1);
        }
    }
}
