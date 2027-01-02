using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Somebody you might have seen, off the gallery in Morrow General. There's a corridor to a chapel, and no chapel at the
    /// end of it; cross the end of it and there's a figure there, for as long as it takes to doubt it. Go after it and there
    /// it is again, further on, and then in the wall. You can walk through the wall.
    /// It asks one question and leaves you its mask. What that's for is another day's business.
    public class Penitent : MonoBehaviour
    {
        /// The corridor and the room past it, as drawn: where each ends, and how far along the gallery they are.
        public const float End = -1330, Far = -1900, Near = -300, Side = -466, Wide = 150, Wall = -150, High = 250;
        public const float Mouth = (Near + Side) / 2;
        /// Where it stands.
        public static readonly Vector3 Stands = V(-1790, Infirmary.Up, -308);

        /// The room: white, lit from nowhere, with just enough in the corners to tell you they're there.
        public static readonly Color Blank = new(1, 1, 0.985f);

        /// How long you get to see it, and never less than two pictures, however fast they come.
        const float Glimpse = 0.034f;
        /// How high the picture of it is, how close you get, how long it takes to be in your face, and how long it stays.
        const float Tall = 150, TooClose = 250, Lunge = 0.2f;
        /// How long after that it starts to ask, and the silence after: as in tools/sounds.py. How long it stays is up to the recording,
        /// and the second half of the question starts this far through it.
        const float Breath = 1, After = 0.6f, Half = 0.515f;
        /// From the gallery: as far down the corridor as you can see from where you are.
        static readonly float[] Depths = { -1180, -1000, -860, -765 };
        /// In the corridor: how far along you are, and where it is then. The last is halfway into the wall.
        static readonly (float you, float it)[] Steps = { (-770, -1010), (-890, -1130), (-1000, -1230), (-1110, End + 12) };
        const string First = "HAVE YOU EVER SEEN", Second = "THE FACE OF GOD?";

        /// You've got its mask.
        public static bool Met => Game.I.Secrets.Contains((Levels.Hospital, Stands));
        /// When it gave you that, by the level's clock.
        public static float Gave { get; private set; } = -99;

        Hospital home;
        Transform figure;
        Material look;
        Light shine;
        bool crossed;
        /// Across the way you came in, until it's said its piece.
        GameObject shut;
        int step, pictures;
        /// Since it was last there to be glimpsed, since you walked in on it, and since it came at you: under 0 until then.
        float shown = -1, watched = -1, close = -1;
        float fade;

        /// You're in there with it, or with where it was.
        static float Stays => Sfx.Long("Angel");
        static float Speech => Stays - Breath - After;
        public static bool Inside(Vector3 at) => at.x < End - 20 && at.x > Far - 20 && Mathf.Abs(at.y - Infirmary.Up) < 200 && at.z > -Wall - 20 && at.z < -Side + 10;
        static bool Along(Vector3 at) => at.x < -725 && at.x >= End - 20 && Mathf.Abs(at.y - Infirmary.Up) < 150 && at.z > -Near && at.z < -Side;
        static bool Passing(Vector3 at) => at.x is > -720 and < -440 && Mathf.Abs(at.y - Infirmary.Up) < 90 && Mathf.Abs(at.z + Mouth) < 150;

        public static Penitent Begin(Hospital home)
        {
            var it = new GameObject("Penitent").AddComponent<Penitent>();
            it.transform.SetParent(home.transform, false);
            it.home = home;
            Gave = -99;
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            DestroyImmediate(quad.GetComponent<Collider>());
            it.figure = quad.transform;
            it.figure.SetParent(it.transform, false);
            it.figure.localScale = new(Tall * 528 / 522, Tall, 1);
            var r = quad.GetComponent<Renderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            it.look = r.material = new Material(Kit.I.Picture("Angel")) { color = Color.white * 1.4f };
            it.shine = new GameObject("Shine").AddComponent<Light>();
            it.shine.transform.SetParent(it.figure, false);
            (it.shine.type, it.shine.range, it.shine.color) = (LightType.Point, 520, new(0.93f, 0.97f, 1));
            it.Hide();
            it.Paper();
            return it;
        }

        /// Every side of the room, including the one you came in by.
        void Paper()
        {
            const float x0 = Far + 1, x1 = End - 19, z0 = Wall - 1, z1 = Side + 1, y0 = Infirmary.Up + 0.5f, y1 = Infirmary.Up + High - 1;
            GameObject Put(Vector3 middle, Vector3 facing, float wide, float high, float shade)
            {
                var side = GameObject.CreatePrimitive(PrimitiveType.Quad);
                DestroyImmediate(side.GetComponent<Collider>());
                side.transform.SetParent(transform, false);
                side.transform.SetPositionAndRotation(middle, Quaternion.LookRotation(facing, facing.y == 0 ? Vector3.up : Vector3.right));
                side.transform.localScale = new(wide, high, 1);
                var r = side.GetComponent<Renderer>();
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.material = Kit.I.paper;
                r.material.color = Blank * (shade * 1.3f); // what the camera makes of it is duller
                return side;
            }
            float x = (x0 + x1) / 2, y = (y0 + y1) / 2, z = (z0 + z1) / 2, tall = y1 - y0;
            Put(V(x, y0, z), Vector3.down, z0 - z1, x1 - x0, 0.93f);
            Put(V(x, y1, z), Vector3.up, z0 - z1, x1 - x0, 1.04f);
            Put(V(x, y, z0), Vector3.back, x1 - x0, tall, 0.97f);
            Put(V(x, y, z1), Vector3.forward, x1 - x0, tall, 0.97f);
            Put(V(x0, y, z), Vector3.left, z0 - z1, tall, 1);
            shut = Put(V(x1, y, z), Vector3.right, z0 - z1, tall, 1);
            shut.SetActive(!Met);
        }

        void Hide()
        {
            figure.gameObject.SetActive(false);
            shown = -1;
        }

        /// Flat, and always square on to you. `blink`: with its eyes shut.
        void Stand(Vector3 feet, float t, bool blink = false)
        {
            figure.gameObject.SetActive(true);
            figure.position = feet + Vector3.up * (Tall / 2 + 1);
            figure.rotation = Quaternion.LookRotation(Movement.Flat(figure.position - Game.I.Player.Eye.position));
            var frame = (int)(t * 7) % 8 + (blink ? 8 : 0);
            look.mainTextureOffset = new(frame % 4 / 4f, 0.75f - frame / 4 / 4f);
            shine.intensity = Fx.Bright(2.2f + 0.3f * Mathf.Sin(t * 5) * Mathf.Sin(t * 13));
        }

        /// Whether you'd see it there: on your screen, with nothing in the way.
        static bool Seen(Vector3 feet)
        {
            var middle = feet + Vector3.up * 75;
            var on = Camera.main.WorldToViewportPoint(middle);
            return on.z > 0 && on.x is > 0.02f and < 0.98f && on.y is > 0.05f and < 0.95f && World.Clear(Game.I.Player.Eye.position, middle);
        }

        void Show(Vector3 feet)
        {
            (shown, pictures) = (0, 0);
            Stand(feet, Random.value * 8);
        }

        void Update()
        {
            var game = Game.I;
            if (!game.Playing) return;
            if (fade > 0) game.Dark = fade = Mathf.MoveTowards(fade, 0, Time.deltaTime * 1.4f);
            if (Met || (game.Unarmed && close < 0)) return;
            var at = game.Player.State.position;
            if (close >= 0) Ask();
            else if (Inside(at) || watched >= 0) Wait(at);
            else if (shown >= 0)
            {
                shown += Time.deltaTime;
                if (++pictures >= 2 && shown >= Glimpse) Hide();
            }
            else if (Along(at))
            {
                crossed = true;
                if (step == Steps.Length || at.x > Steps[step].you || !Seen(V(Steps[step].it, Infirmary.Up, Mouth))) return;
                Show(V(Steps[step++].it, Infirmary.Up, Mouth));
                Sfx.At("Glimpse", figure.position, 0.5f);
            }
            else if (!Passing(at)) (crossed, step) = (crossed && Vector3.Distance(at, V(-700, Infirmary.Up, Mouth)) < 420, 0);
            else if (!crossed)
                foreach (var deep in Depths)
                {
                    // Near the end of it, on the side you'll see first.
                    var spot = V(deep, Infirmary.Up, Mouth + (deep > -900 ? 42 * Mathf.Sign(at.z + Mouth) : 0));
                    if (!Seen(spot)) continue;
                    crossed = true;
                    Show(spot);
                    break;
                }
        }

        /// It's stood at the front, and it lets you look.
        void Wait(Vector3 at)
        {
            if (watched < 0) watched = 0;
            watched += Time.deltaTime;
            Stand(Stands, watched, Mathf.Repeat(watched, 2.3f) < 0.16f);
            if (Movement.Flat(at - Stands).magnitude > TooClose) return;
            close = 0;
            Sfx.Play("Whoosh", 0.8f);
            Sfx.Play("Angel", 1, 0, Lunge);
        }

        void Ask()
        {
            var game = Game.I;
            var eye = game.Player.Eye;
            if (close == 0) home.Look(eye.position, eye.rotation);
            close += Time.deltaTime;
            if (close < Lunge)
            {
                // Three steps, and it doesn't take any of them.
                var way = Movement.Flat(Stands - eye.position);
                Stand(eye.position + Vector3.down * 118 + way * (1 - (int)(close / Lunge * 3 + 1) * 0.27f), close);
                return;
            }
            Hide();
            if (close < Lunge + Stays) return;
            home.LetGo();
            (close, watched, fade) = (-1, -1, 1);
            game.Secrets.Add((Levels.Hospital, Stands));
            game.Keep(game.LevelIndex);
            Gave = game.Clock;
            shut.SetActive(false);
            Sfx.Play("Take");
        }

        /// How much closer it's got by now, which way its fingers lie, and what its eyes are doing.
        static (int fingers, int eyes) Face(float t)
        {
            bool Between(float a, float b) => t > a && t < b;
            var eyes = Between(1.55f, 1.95f) ? 1 : Between(0.7f, 0.76f) || Between(0.88f, 0.94f) || Between(3.3f, 3.36f) || Between(Stays - 0.75f, Stays - 0.65f) ? 2 : Between(0.76f, 0.88f) || Between(3.36f, 3.5f) || t > Stays - 0.65f ? 3 : 0;
            return (((int)(t * 6) % 8) switch { 2 or 3 => 1, 5 or 6 => 2, _ => 0 }, eyes);
        }

        /// In your face, and nothing else there is.
        public void Draw()
        {
            if (close < Lunge) return;
            var t = close - Lunge;
            Paint.Shade(Color.black);
            var (fingers, eyes) = Face(t);
            var shake = (int)(t * 12);
            Paint.Cell("AngelClose", eyes, fingers, 4, 3, 1.12f + 0.07f * t, new(Mathf.Sin(shake * 7.3f) * 0.003f, Mathf.Sin(shake * 4.1f) * 0.004f));
            float middle = Mathf.Round(Paint.Width / 2), y = Paint.Height - 92;
            void Say(string words, float from, float down)
            {
                if (t > from) Paint.Text(words[..Mathf.Min(words.Length, (int)((t - from) / (Speech * 0.4f) * words.Length) + 1)], middle - Paint.Measure(words, "Ink") / 2, y + down, "Ink", Color.white, 0, Color.black);
            }
            Paint.Fill(0, y - 12, Paint.Width, t > Breath ? 104 : 0, new Color(0, 0, 0, 0.85f));
            Say(First, Breath, 0);
            Say(Second, Breath + Speech * Half, 40);
        }

        void OnDestroy() => Destroy(look);
    }
}
