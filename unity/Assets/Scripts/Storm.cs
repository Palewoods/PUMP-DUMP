using UnityEngine;

namespace PumpDump
{
    /// Water to the horizon. `ship`: half its width, where its bow starts to narrow, how long that takes, and its stern.
    public class Sea : MonoBehaviour
    {
        const float Step = 90;

        public static Sea Put(Transform root, Vector3 a, Vector3 b, float swell, float way, Vector4 ship)
        {
            var go = new GameObject("Sea");
            go.transform.SetParent(root, false);
            go.transform.position = (a + b) / 2;
            int across = Mathf.CeilToInt(Mathf.Abs(b.x - a.x) / Step), along = Mathf.CeilToInt(Mathf.Abs(b.z - a.z) / Step);
            var at = new Vector3[(across + 1) * (along + 1)];
            var corners = new int[across * along * 6];
            for (int j = 0, c = 0; j <= along; j++)
                for (var i = 0; i <= across; i++)
                {
                    var k = j * (across + 1) + i;
                    at[k] = new((i / (float)across - 0.5f) * Mathf.Abs(b.x - a.x), 0, (j / (float)along - 0.5f) * Mathf.Abs(b.z - a.z));
                    if (i == across || j == along) continue;
                    foreach (var n in new[] { k, k + across + 1, k + 1, k + 1, k + across + 1, k + across + 2 }) corners[c++] = n;
                }
            var mesh = new Mesh { name = "Sea", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, vertices = at, triangles = corners };
            mesh.bounds = new Bounds(Vector3.zero, new Vector3(Mathf.Abs(b.x - a.x), 1200, Mathf.Abs(b.z - a.z)));
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.sharedMaterial = new Material(Kit.I.sea);
            r.sharedMaterial.SetFloat("_Swell", swell);
            r.sharedMaterial.SetFloat("_Way", way);
            r.sharedMaterial.SetVector("_Ship", ship);
            return go.AddComponent<Sea>();
        }
    }

    /// Rain, a rolling sea and lightning. A moment after each flash the thunder arrives, and the ship jumps under everybody.
    /// The ship itself never moves: the sea and your head lean instead, so nothing standing on her has to.
    public class Storm : MonoBehaviour
    {
        /// Between one flash and the next, and how long the thunder takes to get here.
        public const float Soonest = 8, Latest = 15, Nearest = 0.35f, Furthest = 1;
        const float Rain = 1100, Fall = 1900, Around = 720, Sea = -420, Rail = 890;
        static readonly Vector3 Wind = new(420, 0, 260);

        public static Storm I { get; private set; }
        /// How many times she's been thrown about.
        public int Lurches { get; private set; }

        Mood mood;
        Light sun;
        Transform sea;
        ParticleSystem rain, mist;
        readonly LineRenderer[] bolts = new LineRenderer[2];
        float untilFlash = 5, sinceFlash = 9, untilThunder = -1, owed, untilWave, rumble;
        /// How far she's been knocked over, and how fast.
        float knock, knocking;
        /// How far over she's being steered, and how far over she is altogether.
        public float Heel { get; set; }
        public float Lean { get; private set; }

        public static void Begin(Mood mood)
        {
            var storm = new GameObject("Storm").AddComponent<Storm>();
            storm.mood = mood;
            storm.sun = RenderSettings.sun;
            storm.sea = FindAnyObjectByType<Sea>().transform;
        }

        void Awake()
        {
            I = this;
            rain = Fx.I.Particles("Rain", Kit.I.rain, 1, 1, 1, 1, flying: true);
            var main = rain.main;
            main.gravityModifier = 0;
            var look = rain.GetComponent<ParticleSystemRenderer>();
            (look.lengthScale, look.velocityScale) = (1, 0.028f);
            mist = Fx.I.Particles("Mist", Kit.I.puff, 4, 2, 0.6f, 1);
            main = mist.main;
            main.gravityModifier = 0.7f;
            for (var i = 0; i < bolts.Length; i++)
            {
                bolts[i] = new GameObject("Bolt").AddComponent<LineRenderer>();
                bolts[i].transform.SetParent(transform);
                bolts[i].sharedMaterial = Kit.I.bolt;
                bolts[i].shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                bolts[i].enabled = false;
            }
        }

        void OnDisable()
        {
            if (Game.I && Game.I.Player) Game.I.Player.Sway = 0;
        }

        void Update()
        {
            if (!Game.I.Playing) return;
            var dt = Time.deltaTime;
            Roll(dt);
            Weather(dt);
            sinceFlash += dt;
            if ((untilFlash -= dt) <= 0) Flash();
            if (untilThunder >= 0 && (untilThunder -= dt) < 0) Lurch();
            if ((rumble -= dt) > 0) Game.I.Player.Shake(0.75f);
            Shine();
        }

        // ---- lightning ----

        /// Lightning, somewhere you'll mostly see it. The thunder follows.
        public void Flash()
        {
            untilFlash = Random.Range(Soonest, Latest);
            sinceFlash = 0;
            untilThunder = Random.Range(Nearest, Furthest);
            var eye = Game.I.Player.Eye;
            var way = Quaternion.Euler(0, eye.eulerAngles.y + Random.Range(-50f, 50f), 0) * Vector3.forward;
            var foot = Movement.Flat(eye.position) + way * 3000 + Vector3.up * Sea;
            var side = Vector3.Cross(Vector3.up, way);
            // Down in a crooked line, with one branch off it.
            const int bends = 15;
            var at = foot + Vector3.up * 3400 + side * Random.Range(-500f, 500f);
            bolts[0].positionCount = bends;
            for (var i = 0; i < bends; i++)
            {
                bolts[0].SetPosition(i, at);
                at = Vector3.Lerp(at, foot, 1f / (bends - i)) + side * (Random.Range(-130f, 130f) * (i < bends - 2 ? 1 : 0));
            }
            at = bolts[0].GetPosition(5);
            var off = side * (Random.value < 0.5f ? -1 : 1);
            bolts[1].positionCount = 7;
            for (var i = 0; i < 7; i++, at += off * Random.Range(40f, 190f) + Vector3.down * Random.Range(60f, 210f)) bolts[1].SetPosition(i, at);
            (bolts[0].widthMultiplier, bolts[1].widthMultiplier) = (60, 28);
            sun.transform.rotation = Quaternion.LookRotation(-way + Vector3.down * 0.8f);
        }

        /// 1 at the strike, a flicker, and gone within a second.
        public static float Glare(float since) => since < 0.12f ? Mathf.Exp(-14 * since) : 0.85f * Mathf.Exp(-5 * (since - 0.12f));

        void Shine()
        {
            var f = Glare(sinceFlash);
            if (f < 0.01f) f = 0;
            foreach (var bolt in bolts) bolt.enabled = f > 0.3f;
            var pale = new Color(0.62f, 0.7f, 0.86f);
            var fog = Color.Lerp(mood.fog, pale * 0.8f, f * 0.75f);
            RenderSettings.fogColor = fog;
            RenderSettings.ambientSkyColor = Color.Lerp(mood.sky, pale, f * 0.8f);
            RenderSettings.ambientEquatorColor = Color.Lerp(Color.Lerp(mood.sky, mood.ground, 0.5f) * 0.95f, pale * 0.7f, f * 0.8f);
            sun.color = Color.Lerp(mood.sun, new Color(0.8f, 0.88f, 1), f * 4);
            sun.intensity = mood.sunPower + 7 * f;
            if (f == 0) sun.transform.rotation = Quaternion.LookRotation(mood.sunWay);
            var sky = RenderSettings.skybox;
            sky.SetColor("_Horizon", fog);
            sky.SetColor("_Top", Color.Lerp(mood.top, pale * 0.5f, f));
            sky.SetColor("_Cloud", Color.Lerp(mood.cloud, pale * 1.5f, f));
        }

        // ---- the ship ----

        /// The thunder, and with it the sea: everybody aboard is thrown to one side.
        public void Lurch()
        {
            Lurches++;
            var side = Lurches % 2 == 0 ? 1 : -1;
            untilThunder = -1;
            rumble = 0.55f;
            knocking += side * 11;
            Sfx.Play("Thunder");
            Sfx.Play("Groan", 0.8f, 0.08f, 0.25f);
            Game.I.Player.Shake(1.15f);
            Game.I.Lurch(new Vector3(side * 300, 170, 0));
            var z = Game.I.Player.State.position.z;
            for (var i = 0; i < 5; i++) Wave(-side, z + (i - 2) * 230 + Random.Range(-80f, 80f), 1.5f);
        }

        void Roll(float dt)
        {
            knocking += (-10 * knock - 2.4f * knocking) * dt;
            knock += knocking * dt;
            var t = Time.time;
            var lean = 1.5f * Mathf.Sin(t * 0.62f) + 0.6f * Mathf.Sin(t * 1.07f + 1) + knock + Heel;
            Lean = lean;
            sea.rotation = Quaternion.Euler(0.5f * Mathf.Sin(t * 0.5f), 0, lean);
            // Leaning is measured across the ship, so looking along her it tips you and looking over the side it doesn't.
            Game.I.Player.Sway = lean * 0.8f * Mathf.Cos(Game.I.Player.Yaw) * Settings.Shake.Value;
        }

        // ---- water in the air ----

        void Weather(float dt)
        {
            var eye = Game.I.Player.Eye.position;
            var top = Mathf.Max(eye.y + 430, 700);
            var down = Wind + Vector3.down * Fall;
            for (owed += Rain * dt; owed >= 1; owed--)
            {
                var spot = Random.insideUnitCircle * Around;
                var lasts = (top - Sea) / Fall;
                var from = new Vector3(eye.x + spot.x, top, eye.z + spot.y) - Movement.Flat(down) * ((top - eye.y) / Fall);
                var lands = World.CastRay(from, down * lasts, out var hit);
                if (lands) lasts *= hit.fraction;
                Fx.Emit(rain, from, down, 1.1f, lasts, Color.white);
                if (lands && hit.normal.y > 0.6f) Fx.Emit(mist, hit.point + Vector3.up * 3, Vector3.up * 40, Random.Range(5f, 10f), 0.16f, new Color(0.75f, 0.8f, 0.85f, 0.4f));
            }
            if ((untilWave -= dt) > 0) return;
            untilWave = Random.Range(1.2f, 3.4f);
            Wave(Random.value < 0.5f ? -1 : 1, eye.z + Random.Range(-300f, 1100f), Random.Range(0.6f, 1.1f));
        }

        /// One breaking on her side, and coming over it.
        void Wave(int side, float z, float size)
        {
            var at = new Vector3(side * Rail, 10, z);
            for (var i = 0; i < 16; i++)
                Fx.Emit(mist, at + new Vector3(0, Random.Range(-60f, 30f), Random.Range(-130f, 130f) * size), new Vector3(-side * Random.Range(60f, 330f), Random.Range(260f, 620f), Random.Range(20f, 160f)) * size,
                    Random.Range(50f, 120f) * size, Random.Range(0.8f, 1.4f), new Color(0.72f, 0.78f, 0.82f, Random.Range(0.25f, 0.6f)), Random.value * 360);
            Sfx.At("Wave", at, 0.7f * size);
        }
    }
}
