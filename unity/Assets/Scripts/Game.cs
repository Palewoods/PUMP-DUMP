using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace PumpDump
{
    /// The run: loads levels, ticks everyone in order, and decides when you've died or got out.
    /// Lives in the Main scene with the camera; each level is built from scratch in a scene of its own.
    public class Game : MonoBehaviour
    {
        /// How close to the exit's middle counts, and between which heights.
        const float ExitRadius = 110, ExitBelow = -20, ExitAbove = 250;
        /// Go this long without hitting anybody and you hear every heart left, through the walls; sooner once there are only
        /// a few. It lasts this long after you've hit one.
        const float Lull = 15, ShortLull = 5, Hears = 12;
        const int Few = 5;
        /// The world is drawn this many pixels tall, then blown up.
        public const int Lines = 360;

        public static Game I { get; private set; }
        /// How far we are from the last tick to the next, 0..1.
        public static float Blend => Mathf.Clamp01((Time.time - Time.fixedTime) / Time.fixedDeltaTime);

        public Player Player { get; private set; }
        public Weapons Weapons { get; private set; } = new(Levels.Training);
        public HeartRules Heart { get; private set; } = new();
        public Health Health { get; } = new();
        public Upgrades Upgrades { get; set; } = new();
        public Boosts Boosts { get; private set; } = Boosts.None;
        public Menu Menu { get; private set; }
        public Music Music { get; private set; }
        /// The opening, while it's on.
        public Ritual Ritual { get; private set; }
        /// What's been found this run that was hidden, by level and place. Spare hearts stay found when you start a level again.
        public readonly HashSet<(int level, Vector3 at)> Secrets = new();
        public int SecretsFound
        {
            get
            {
                var found = 0;
                foreach (var (level, _) in Secrets) if (level == LevelIndex) found++;
                return found;
            }
        }
        int Hearts
        {
            get
            {
                var found = 0;
                foreach (var (level, at) in Secrets) if (System.Array.IndexOf(Levels.All[level].hearts, at) >= 0) found++;
                return found;
            }
        }
        /// What only the City has: its train and its armoured car, and somebody on hold.
        public City City { get; private set; }
        public Customer Customer { get; private set; }
        /// And what only the Tower has: floors.
        public Tower Tower { get; private set; }
        /// And the Suburbs: a man to find.
        public Errand Errand { get; private set; }
        /// What you need telling right now, if anything.
        public string Prompt => City && City.Prompt != null ? City.Prompt : Tower ? Tower.Prompt : Asking ? Asking.Live ? $"LOCKED. IT WANTS {Asking.plan.Name}" : "THERE'S NO POWER TO IT" : null;
        /// The gate you're stood at without what it wants.
        public Gate Asking => gates.Find(g => g.Asking);
        /// The next one that's shut.
        public Gate Shut => gates.Find(g => !g.Open);
        readonly List<Gate> gates = new();
        /// Where a scene has put your eyes, if one's got hold of you.
        public (Vector3 at, Quaternion turn)? Eyes => Tower ? Tower.Now.Eyes : Errand ? Errand.Eyes : null;
        /// Nothing in your hands and nothing to fight, for as long as that lasts.
        public bool Unarmed => Eyes != null;
        /// How dark it's gone, and how far the music and the street have faded: 0..1.
        public float Dark { get; set; }
        public float Hush => Customer ? Customer.Hush : Errand ? Errand.Hush : 0;
        /// Everybody in the level, whether they've turned up yet or not.
        public IReadOnlyList<Hunter> Crowd => hunters;
        /// You've seen it, this run.
        public bool Woken { get; set; }
        /// The level whose beginning you've sat through already, if it's got one. Once is enough.
        public int Opened { get; set; }
        /// Your heart's been in hyper, this run. It won't do it twice.
        public bool Hyped { get; set; }
        public bool Playing => Menu.Current == Menu.Screen.None;

        /// How things stood when you got to a checkpoint: where it is, who was dead, and what you'd got.
        [System.Serializable]
        public class Stop
        {
            public Vector3 at;
            public int next, kills, heard;
            public float clock;
            public bool blocked;
            public List<int> dead;
            public List<Vector3> taken;
            public Weapons.Kept weapons;
        }
        Stop saved;
        /// Whether there's one to go back to, and when you got to the last.
        public bool Saved => saved != null;
        public float Stopped { get; private set; }
        public Vector3? NextStop => Level.errand == null && stop < Level.stops.Length ? Level.stops[stop] : null;
        /// What's been picked up in this level, by place.
        public HashSet<Vector3> Taken { get; private set; } = new();

        /// The run's choices, kept for retries and the next level.
        public int LevelIndex { get; set; } = Levels.Forest;
        public int TierIndex { get; set; } = 1;
        public Perk Perk { get; set; }

        public Level Level => Levels.All[LevelIndex];
        public Tier Tier => Kit.I.heart.tiers[TierIndex];
        /// How your heart's going right now.
        public Tier Rate => Heart.hyper ? Kit.I.heart.hyper : Tier;
        public int Hunters { get; private set; }
        public int Left { get; private set; }
        public int Kills { get; private set; }
        public float Clock { get; private set; }
        public bool ExitOpen => Level.exit != null && ((Errand ? Errand.Out : !Shut) || Cheats.Free);
        public List<Upgrades.Offer> Offers => Upgrades.Offers(Perk, Levels.Next(LevelIndex));
        /// Hearing their hearts: everyone left shows through walls. Only where they've all got to be found.
        public bool Hearing => hearing > 0;
        /// When you started to.
        public float HeardAt { get; private set; }
        /// What last hurt you.
        public string Cause { get; private set; }
        public float Power => Heart.Power(Kit.I.heart.fullPowerAbove);

        readonly List<Hunter> hunters = new();
        Scene scene;
        int revives, levels, heard, stop;
        float untilBeat, hearing;
        /// Seconds left to start your heart again, how many squeezes that's had, and whether you've had your chance since the
        /// last checkpoint. Then how long nothing can hurt you.
        float dying, safe;
        int pumps;
        bool winded;
        public bool Dying => dying > 0;
        /// How much of that time's left, 0..1, and how many more squeezes it needs.
        public float DyingLeft => dying / Kit.I.heart.windTime;
        public int PumpsLeft => Kit.I.heart.windPumps - pumps;
        /// When you last got away with it.
        public float Risen { get; private set; } = -99;
        AudioSource air;
        ColorAdjustments brightness;

        void Awake()
        {
            I = this;
            Application.runInBackground = true;
            Settings.Begin();
            Physics.gravity = Vector3.down * 900;
            var volume = new GameObject("Look").AddComponent<Volume>();
            volume.isGlobal = true;
            volume.sharedProfile = Kit.I.look;
            // The player's brightness, over that.
            var over = new GameObject("Brightness").AddComponent<Volume>();
            over.isGlobal = true;
            over.priority = 1;
            brightness = over.profile.Add<ColorAdjustments>();
            brightness.postExposure.overrideState = true;
            air = gameObject.AddComponent<AudioSource>();
            air.loop = true;
            Player = Player.Create();
            Menu = new Menu();
            Music = gameObject.AddComponent<Music>();
            gameObject.AddComponent<Hud>();
        }

        // Not in Awake: until this scene has finished loading, a level built now would land in it and never leave.
        void Start()
        {
            // Something to stand on behind the menus.
            Load();
            Hold();
            Dev.Begin(this);
        }

        // ---- flow ----

        /// Start (or start again) with the level, heart rate and perk picked.
        public void Play()
        {
            saved = null;
            Retry();
        }

        /// From the last checkpoint, if you've got to one.
        public void Retry()
        {
            Keep(LevelIndex);
            Weapons = saved != null ? new Weapons(saved.weapons) : new Weapons(LevelIndex);
            Heart = new HeartRules { bpm = Tier.bpm };
            Boosts = Boosts.Of(Tier, 1);
            var most = Tier.health + Found.Spare * Hearts;
            Health.Reset(most, most);
            Health.flash = 0;
            revives = 0;
            untilBeat = dying = safe = 0;
            winded = squeezing = false;
            Risen = -99;
            Load();
            Menu.Show(Menu.Screen.None);
            Carry();
            if (LevelIndex != Levels.Forest || Woken) return;
            Woken = true;
            Ritual = Ritual.Begin();
        }

        /// The run as it stands, for another day: from the last checkpoint, or the start of `level`. After the last level
        /// there's nothing to keep, and training was never part of it.
        public void Keep(int level)
        {
            if (LevelIndex == Levels.Training) return;
            if (level == 0)
            {
                Run.Drop();
                return;
            }
            var run = new Run { level = level, tier = TierIndex, perk = Perk, woken = Woken, hyped = Hyped, upgrades = Upgrades, stopped = saved != null && level == LevelIndex };
            if (run.stopped) run.stop = saved;
            foreach (var (where, at) in Secrets)
            {
                run.secretLevels.Add(where);
                run.secrets.Add(at);
            }
            Run.Keep(run);
        }

        /// Where you left off, if that's still there.
        public bool Continue()
        {
            if (Run.Read() is not { } run) return false;
            (LevelIndex, TierIndex, Perk, Woken, Hyped, Upgrades) = (run.level, run.tier, run.perk, run.woken, run.hyped, run.upgrades);
            Secrets.Clear();
            for (var i = 0; i < run.secrets.Count; i++) Secrets.Add((run.secretLevels[i], run.secrets[i]));
            saved = run.stopped ? run.stop : null;
            Retry();
            return true;
        }

        /// On your feet, with everybody looking at you.
        public void Wake()
        {
            Ritual = null;
            (Heart.held, Heart.blood) = (false, 1);
            Health.flash = Clock = 0;
            Hunter.said = null;
            Weapons.drawnFor = 0;
            Player.Place(Level.spawn);
        }

        /// Stop the world and free the mouse for a menu; and let go again.
        public void Hold()
        {
            Time.timeScale = 0;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        public void Carry()
        {
            Time.timeScale = 1;
            GameInput.Clear();
            if (Dev.Running) return;
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        void Load()
        {
            var old = scene;
            scene = SceneManager.CreateScene("Level " + levels++);
            SceneManager.SetActiveScene(scene);
            if (old.IsValid())
            {
                foreach (var thing in old.GetRootGameObjects()) thing.SetActive(false);
                SceneManager.UnloadSceneAsync(old).completed += _ => Resources.UnloadUnusedAssets();
            }
            hunters.Clear();
            gates.Clear();
            coming.Clear();
            noisy = -9;
            Ritual = null;
            City = null;
            Customer = null;
            Tower = null;
            Errand = null;
            Dark = 0;
            var sound = System.Array.Find(Kit.I.sounds, s => s.name == Level.air);
            if (air.clip != sound) (air.clip = sound).LoadAudioData();
            if (!air.isPlaying) air.Play();
            var built = Levels.Build(LevelIndex, new GameObject("Level").transform);
            Routes.Lay(built.root);
            Fx.Create();
            Light(Level.mood, built.lamps);
            foreach (var part in built.parts)
                foreach (var (at, times) in part.lamps) Lamp(at, part.mood ?? Level.mood, part.root, times);
            for (var i = 0; i < Level.hunters.Length; i++) hunters.Add(Hunter.Spawn(Level.hunters[i], i, Level.looks?[i] ?? i % 4, LevelIndex == Levels.Training, i < Level.yaws?.Length ? Level.yaws[i] : null));
            Hunter.said = null;
            foreach (var feet in Level.dummies) Dummy.Spawn(feet, Quaternion.Euler(0, 180, 0));
            if (Level.exit is { } exit) Exit.Put(exit);
            Found.when = -99;
            Found.kept = null;
            Taken = saved != null ? new(saved.taken) : new();
            foreach (var (gun, at) in Level.guns) if (!Taken.Contains(at)) Found.Put(gun, at);
            foreach (var (odd, at) in Level.secrets) if (!Taken.Contains(at)) Found.Put(Odd.Of(odd), at, odd);
            foreach (var at in Level.hearts) if (!Secrets.Contains((LevelIndex, at))) Found.Put(null, at);
            foreach (var at in Level.rockets) if (!Taken.Contains(at)) Found.Rockets(at);
            foreach (var plan in Level.locks)
            {
                if (plan.wide > 0) gates.Add(Gate.Put(plan));
                for (var i = 0; i < plan.ambush.Length; i++) hunters[plan.first + i].Sleep();
                if (Taken.Contains(plan.at)) Spring(plan);
                else if (plan.piece != Piece.Power && !plan.kept) Found.Key(plan, plan.at);
            }
            Hunters = Left = hunters.FindAll(h => !h.Harmless).Count;
            (Kills, Clock, heard, stop, Stopped) = saved != null ? (saved.kills, saved.clock, saved.heard, saved.next, -99) : (0, 0, 0, 0, -99);
            hearing = 0;
            HeardAt = -9;
            if (Level.storm) Storm.Begin(Level.mood);
            Player.Place(saved?.at ?? Level.spawn);
            if (Level.tower) Tower = Tower.Begin(built);
            if (Level.errand != null) Errand = Level.errand(built.root);
            City = Errand as City;
            if (City) Customer = Customer.Begin(built.root);
            foreach (var i in saved?.dead ?? new()) hunters[i].Bury();
            if (Tower) Tower.Resume(Player.State.position);
            if (saved == null) return;
            if (City) City.Resume(saved.at, saved.blocked);
        }

        public void Forget() => saved = null;

        /// The furthest checkpoint you've got to, if it's a new one.
        void Mark()
        {
            if (Level.errand != null)
            {
                // In any order, and then once more each on the way out, if there's a way back to them.
                var twice = Errand.Out && Level.stops.Length * 2 <= 31 ? Level.stops.Length : 0;
                for (var i = 0; i < Level.stops.Length; i++)
                {
                    var (at, mark) = (Level.stops[i], 1 << (i + twice));
                    if ((stop & mark) != 0 || Vector3.Distance(Player.State.position, at) > Errand.Beside || (City && City.Here != City.Where(at))) continue;
                    stop |= mark;
                    Save(at);
                    return;
                }
                return;
            }
            for (var i = Level.stops.Length - 1; i >= stop; i--)
            {
                var at = Level.stops[i];
                if (Player.State.position.z < at.z) continue;
                stop = i + 1;
                Save(at);
                return;
            }
        }

        /// Back to here, and to how things are now, if it goes wrong.
        public void Save(Vector3 at)
        {
            Stopped = Clock;
            saved = new Stop { at = at, next = stop, kills = Kills, heard = heard, clock = Clock, blocked = City && City.Blocked, dead = new(), taken = new(Taken), weapons = Weapons.Keep() };
            for (var k = 0; k < hunters.Count; k++) if (!hunters[k].Alive) saved.dead.Add(k);
            winded = false;
            Keep(LevelIndex);
            Sfx.Play("Heartbeat", 1.4f);
        }

        /// You've got what opens a gate, and they know.
        public void Got(Lock plan)
        {
            Save(plan.at + Vector3.up);
            Spring(plan);
        }

        /// Who's on their way, since you picked something up that wasn't yours.
        readonly List<Hunter> coming = new();
        float untilNext, waited;
        const float Apart = 0.45f, Patience = 5;

        void Spring(Lock plan)
        {
            for (var i = 0; i < plan.ambush.Length; i++) coming.Add(hunters[plan.first + i]);
            (untilNext, waited) = (1, 0);
        }

        /// One at a time, and never where you're looking, unless you never look away.
        void Ambush(float dt)
        {
            coming.RemoveAll(h => !h.Alive || !h.Dormant);
            if (coming.Count == 0 || (untilNext -= dt) > 0) return;
            waited += dt;
            var eye = Player.Eye;
            bool Seen(Hunter who)
            {
                var head = who.Feet + Vector3.up * 50;
                return Vector3.Dot(eye.forward, (head - eye.position).normalized) > 0.4f && World.Clear(eye.position, head);
            }
            var next = coming.Find(h => !Seen(h)) ?? (waited > Patience ? coming[0] : null);
            if (!next) return;
            next.Rouse(true);
            (untilNext, waited) = (Apart, 0);
        }

        float noisy = -9;

        /// Everybody near enough to hear that comes to see about it: by ear, so round corners, but not through a shut gate.
        public void Noise(float reach)
        {
            if (Clock - noisy < 0.3f) return;
            noisy = Clock;
            var from = Player.State.position;
            foreach (var hunter in hunters)
                if (hunter.Unwary && Vector3.Distance(hunter.Feet, from) is var off && off < reach && (World.Clear(Player.EyePosition, hunter.Feet + Vector3.up * 60) || Routes.Length(from, hunter.Feet) < reach * 1.25f))
                    hunter.Hear(from);
        }

        /// A lamp, and the glow round it. It goes with `parent`, if that goes anywhere. One in a room so many `times` too big
        /// has that much further to reach.
        public static void Lamp(Vector3 at, Mood mood, Transform parent = null, float times = 1)
        {
            var lamp = new GameObject("Light").AddComponent<Light>();
            lamp.type = LightType.Point;
            lamp.transform.position = at;
            lamp.transform.SetParent(parent, true);
            lamp.color = mood.lamp;
            lamp.range = mood.lampRange * times;
            lamp.intensity = Fx.Bright(mood.lampPower) * times * times;
            Halo.Put(at, mood.lamp, 130 * times).transform.SetParent(lamp.transform, true);
        }

        static void Light(Mood mood, List<(Vector3, float)> lamps)
        {
            Dress(mood);
            foreach (var (at, times) in lamps) Lamp(at, mood, null, times);
        }

        static Light sun;

        /// The sky, the fog and the sun of a mood, in place of whatever was there.
        public static void Dress(Mood mood)
        {
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = mood.fog;
            RenderSettings.fogStartDistance = mood.near;
            RenderSettings.fogEndDistance = mood.far;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = mood.sky;
            RenderSettings.ambientEquatorColor = Color.Lerp(mood.sky, mood.ground, 0.5f) * 0.95f;
            RenderSettings.ambientGroundColor = mood.ground;
            var sky = new Material(Kit.I.sky);
            sky.SetColor("_Horizon", mood.fog);
            sky.SetColor("_Top", mood.top);
            sky.SetColor("_Cloud", mood.cloud);
            sky.SetFloat("_Stars", mood.stars);
            RenderSettings.skybox = sky;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            RenderSettings.customReflectionTexture = Reflection(mood);
            foreach (var name in new[] { "Asphalt", "Deck", "Marble", "Paving", "Roof" }) Kit.I.Picture(name).SetFloat("_Wet", mood.wet);

            // The last level's goes when that does, a moment from now.
            if (!sun || sun.gameObject.scene != SceneManager.GetActiveScene()) sun = new GameObject("Sun").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = mood.sun;
            sun.intensity = mood.sunPower;
            sun.enabled = mood.sunPower > 0;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 0.85f;
            sun.transform.rotation = Quaternion.LookRotation(mood.sunWay);
            RenderSettings.sun = sun;
        }

        /// What metal and puddles mirror: the sky, a bright band at the horizon, and the dark ground.
        static Cubemap Reflection(Mood mood)
        {
            const int N = 32;
            var cube = new Cubemap(N, TextureFormat.RGBAHalf, true) { filterMode = FilterMode.Trilinear };
            for (var face = CubemapFace.PositiveX; face <= CubemapFace.NegativeZ; face++)
            {
                var colours = new Color[N * N];
                for (var i = 0; i < colours.Length; i++)
                {
                    float u = (i % N + 0.5f) / N * 2 - 1, v = 1 - (i / N + 0.5f) / N * 2;
                    var way = (face switch
                    {
                        CubemapFace.PositiveX => new Vector3(1, v, -u), CubemapFace.NegativeX => new Vector3(-1, v, u),
                        CubemapFace.PositiveY => new Vector3(u, 1, -v), CubemapFace.NegativeY => new Vector3(u, -1, v),
                        CubemapFace.PositiveZ => new Vector3(u, v, 1), _ => new Vector3(-u, v, -1),
                    }).normalized;
                    var c = way.y < 0 ? Color.Lerp(mood.fog.linear, mood.ground.linear * 0.6f, Mathf.Clamp01(-way.y * 6)) : Color.Lerp(mood.fog.linear * 1.6f, mood.sky.linear * 0.8f, Mathf.Clamp01(way.y * 2.2f));
                    c += mood.sun.linear * (Mathf.Pow(Mathf.Clamp01(Vector3.Dot(way, -mood.sunWay.normalized)), 14) * mood.sunPower * 1.2f);
                    colours[i] = c;
                }
                cube.SetPixels(colours, face);
            }
            cube.Apply(true, true);
            return cube;
        }

        // ---- every frame ----

        void Update()
        {
            Settings.Apply();
            air.volume = 0.3f * Settings.Air.Value * (1 - Hush);
            brightness.postExposure.value = Mathf.Log(Settings.Brightness.Value, 2);
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset pipeline)
            {
                var scale = Mathf.Clamp((float)Settings.Lines / Screen.height, 0.1f, 1);
                if (Mathf.Abs(pipeline.renderScale - scale) > 1e-3f) pipeline.renderScale = scale;
            }
            Menu.Update();
            if (!Playing) return;
            GameInput.Gather();
            Health.flash = Mathf.MoveTowards(Health.flash, 0, Time.deltaTime * 1.6f);
            Heart.sinceBeat += Time.deltaTime;
            // Their hearts, all together.
            if (Hearing) Kit.I.seen.color = new Color(2.2f, 0.16f, 0.08f, 0.3f + 0.5f * Mathf.Exp(-5 * Mathf.Repeat(Clock * 1.4f, 1)));
            if (Heart.Flatlined) return;
            untilBeat -= Time.deltaTime;
            if (untilBeat > 0) return;
            untilBeat = Mathf.Max(untilBeat + 60f / Heart.bpm, 0);
            Heart.sinceBeat = 0;
            Sfx.Play("Heartbeat", Heart.held ? Mathf.Lerp(0.4f, 1, Heart.pull) : 0.6f, 0.02f);
            if (Heart.held) Player.Kick(0.35f * Mathf.InverseLerp(0.5f, 1, Heart.pull));
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused && Menu != null && Playing && !Dev.Running) Menu.Pause();
        }

        void FixedUpdate()
        {
            if (!Playing) return;
            var dt = Time.fixedDeltaTime;
            if (Ritual)
            {
                Ritual.Tick(dt);
                foreach (var hunter in hunters) hunter.Attend(dt, Ritual && Ritual.Now >= Ritual.Part.Heart);
                GameInput.Clear();
                Clock += dt;
                return;
            }
            if (Unarmed) Player.Still();
            else Player.Tick(dt);
            if (Customer) Customer.Tick(dt);
            if (Tower) Tower.Tick(dt);
            if (Errand) Errand.Tick(dt);
            if (Unarmed) Heart.held = false;
            else
            {
                TickHeart(dt);
                if (!Dying) Weapons.Tick(dt);
            }
            safe -= dt;
            foreach (var hunter in hunters) hunter.Tick(dt);
            Health.Tick(dt);
            Hud.Learn(dt);
            GameInput.Clear();
            Clock += dt;
            Left = 0;
            foreach (var hunter in hunters) if (hunter.Alive && !hunter.Harmless && !hunter.Gone) Left++;
            Ambush(dt);
            if (Left > 0 && Tower && !Tower.Open && !Unarmed && Mathf.Min(Clock, Weapons.sinceHit) > (Left <= Few ? ShortLull : Lull))
            {
                if (!Hearing) HeardAt = Clock;
                hearing = Hears;
            }
            else hearing -= dt;
            if (heard < Level.calls.Length && Player.State.position.z >= Level.calls[heard].z)
            {
                Sfx.Play("Tannoy");
                Hunter.Shout(Level.calls[heard++].words, true);
            }
            if (Health.current > 0 && !Unarmed) Mark();
            if (Dying) return;
            if (Health.current <= 0) Die();
            else if (ExitOpen && Level.exit is { } exit)
            {
                var to = Player.State.position - exit;
                if (Movement.Flat(to).magnitude < ExitRadius && to.y > ExitBelow && to.y < ExitAbove && (!Errand || Errand.Left())) Clear();
            }
        }

        /// The heart in one hand and the revolver in the other.
        public bool Both => Heart.held && !Dying && Weapons.OneHanded(Weapons.current);
        /// Asked to squeeze it, and not done yet.
        bool squeezing;

        public void TickHeart(float dt)
        {
            var tuning = Kit.I.heart;
            Heart.sinceSqueeze += dt;
            Heart.heldFor += dt;
            if (Dying)
            {
                Struggle(dt);
                return;
            }
            // Q pulls the heart out or puts it back. Picking a weapon puts it back too, unless it's one you can hold with it.
            var toggle = GameInput.Pressed(Act.Heart);
            var switching = GameInput.Pressed(Act.Next) || GameInput.Pressed(Act.Previous);
            for (var act = Act.Weapon1; act <= Act.Weapon5; act++) switching |= GameInput.Pressed(act);
            if (toggle || (switching && Heart.held && !Weapons.OneHanded(Weapons.Wanted())))
            {
                Heart.held = toggle && !Heart.held;
                Heart.heldFor = 0;
                Heart.sinceQuick = 99;
                Heart.hasty = false;
                if (!Weapons.OneHanded(Weapons.current)) Weapons.drawnFor = 0;
                Sfx.Play("Rip");
            }
            Heart.sinceHyper += dt;
            // Practice doesn't count.
            if (GameInput.Pressed(Act.Hyper) && Heart.held && !Hyped && !Heart.hyper && !Ritual) Hyper(true);
            Heart.Drain(dt, Rate.lasts);
            if (Heart.hyper && Heart.Flatlined) Hyper(false);
            Heart.sincePulse += dt;
            Heart.sinceTended += dt;
            Heart.sincePerfect += dt;
            Heart.sinceQuick += dt;
            Heart.pull = Heart.held && !Ritual ? Onward.Pull(this) : HeartRules.Unsure;
            var quick = GameInput.Pressed(Act.Quick);
            if (quick && !Heart.held && Heart.sinceQuick < tuning.quickGap) (Heart.hasty, quick) = (true, false);
            // Remembered while that hand's busy with the revolver.
            squeezing = Heart.held && (squeezing || ((quick || GameInput.Pressed(Both ? Act.Hang : Act.Fire)) && Heart.Try(tuning)));
            if (squeezing && Heart.Ready(tuning) && Heart.heldFor > 0.15f && !(Both && Weapons.Loading))
            {
                squeezing = false;
                Squeeze(tuning.squeeze);
            }
            else if (quick && !Heart.held && !Ritual && !Weapons.Swinging && Heart.Ready(tuning))
            {
                Heart.sinceQuick = 0;
                Heart.beside = Weapons.OneHanded(Weapons.current) && !Weapons.Loading;
                Squeeze(tuning.quickSqueeze);
            }
            // A heart running low saps your boosts.
            Boosts = Boosts.Of(Rate, Power);
            if (Heart.Flatlined && !Ritual && !Cheats.God)
            {
                Health.Bleed(tuning.flatlineDamage * dt);
                Cause = "HEART STOPPED";
            }
        }

        void Squeeze(float amount)
        {
            var needed = Heart.Squeeze(amount, Kit.I.heart);
            Sfx.Play("Squelch");
            Player.Kick(0.35f);
            if (Heart.sincePerfect == 0)
            {
                Sfx.Play("Heartbeat", 1, 0.02f);
                Player.Kick(0.35f);
            }
            // Pulse: only for a beat the heart needed, so there's no spamming a full one.
            if (Perk == Perk.Pulse && needed && !Ritual && Heart.sincePulse >= Upgrades.PulseCooldown(Kit.I.heart)) Pulse();
        }

        /// Dead, all but. Out with it, and squeeze it as fast as you can.
        void Struggle(float dt)
        {
            var tuning = Kit.I.heart;
            dying = Mathf.Max(dying - dt, 0);
            if (GameInput.Pressed(Act.Heart) && !Heart.held)
            {
                (Heart.held, Heart.heldFor) = (true, 0);
                Sfx.Play("Rip");
            }
            var squeeze = GameInput.Pressed(Act.Fire) || GameInput.Pressed(Act.Hang) || GameInput.Pressed(Act.Quick);
            if (Heart.held && squeeze && Heart.sinceSqueeze >= tuning.windGap)
            {
                pumps++;
                Heart.sinceSqueeze = 0;
                Sfx.Play("Squelch");
                Player.Shake(0.3f);
            }
            // A rocket that was still on its way can do it too, if killing's good for you.
            if (pumps < tuning.windPumps && Health.current <= 0) return;
            dying = 0;
            safe = tuning.windSafe;
            Risen = Clock;
            Health.current = Mathf.Max(Health.current, tuning.windHealth);
            Heart.held = false;
            Heart.blood = Mathf.Min(0.5f, Heart.room);
            Weapons.drawnFor = untilBeat = 0;
            Player.Shake(0.8f);
            Player.Kick(1.2f);
            Sfx.Play("Thud");
        }

        /// Off it goes, full, and back in your chest; or that was that.
        void Hyper(bool on)
        {
            (Heart.hyper, Heart.sinceHyper, Heart.bpm) = (on, 0, (on ? Kit.I.heart.hyper : Tier).bpm);
            Player.Shake(0.8f);
            Sfx.Play(on ? "Squelch" : "Hurt");
            if (!on) return;
            Hyped = LevelIndex != Levels.Training;
            Heart.Add(1);
            Heart.held = false;
            Weapons.drawnFor = untilBeat = 0;
        }

        void Pulse()
        {
            Heart.sincePulse = 0;
            var radius = Upgrades.PulseRadius(Kit.I.heart);
            var middle = Player.State.position + Vector3.up * 36;
            for (var i = Target.All.Count - 1; i >= 0; i--)
            {
                var target = Target.All[i];
                if (target.Alive && Vector3.Distance(middle, target.Nearest(middle)) <= radius)
                    target.Damage(Upgrades.PulseDamage(Kit.I.heart), (target.Middle - middle).normalized, Wound.Shot);
            }
            Fx.I.Pulse(Player.State.position, radius);
            Player.Shake(0.5f);
            Sfx.Play("Thud");
        }

        /// The floor jumps: everybody goes with it.
        public void Lurch(Vector3 push)
        {
            if (Player.State.onGround) Player.Shove(push);
            foreach (var hunter in hunters) hunter.Stagger(push);
        }

        /// As many clamps on your heart as there are medics alive who've been at it.
        public void Tend() => Heart.Clamp(hunters.FindAll(h => h.Operated && h.Alive).Count);

        public void HunterDied()
        {
            Kills++;
            Player.Refill();
            Tend();
            if (Perk != Perk.Bloodlust) return;
            Health.Heal(Upgrades.BloodlustHeal(Kit.I.heart));
            if (Upgrades.Level(Perk) >= 2) Heart.Add(Upgrades.FrenzyBlood);
        }

        public void HurtPlayer(float damage, string cause = "GUNSHOT")
        {
            if (!Playing || Dev.Safe || Cheats.God || Unarmed || Dying || safe > 0) return;
            Health.Hit(damage * (Heart.hyper ? Kit.I.heart.hyperHurt : 1));
            Cause = cause;
            Player.Shake(0.45f);
            Sfx.Play("Hurt");
        }

        void Die()
        {
            if (!winded)
            {
                if (Heart.hyper) Hyper(false);
                Heart.sinceQuick = 99;
                (winded, dying, pumps, squeezing) = (true, Kit.I.heart.windTime, 0, false);
                (Health.current, Heart.blood) = (0, 0);
                Health.flash = 1;
                Player.Shake(1);
                Sfx.Play("Splat");
                return;
            }
            if (Perk == Perk.SecondHeart && revives < Upgrades.Revives)
            {
                revives++;
                Health.Reset(Health.max * Upgrades.ReviveHealth(Kit.I.heart), Health.max);
                Heart.blood = Mathf.Max(Heart.blood, 0.5f);
                Health.flash = 1;
                Sfx.Play("Heartbeat");
                return;
            }
            Heart.held = false;
            Hold();
            Menu.Show(Menu.Screen.Died);
        }

        /// The level is done.
        public void Clear()
        {
            Heart.held = false;
            Hold();
            Sfx.Play("Exit");
            // An upgrade, if there's a next level to use it in.
            var next = Levels.Next(LevelIndex);
            var upgrade = next != 0 && Offers.Count > 0;
            if (!upgrade) Keep(next);
            Menu.Show(upgrade ? Menu.Screen.Upgrade : Menu.Screen.Cleared);
        }
    }

    /// A soft glow that always faces you.
    public class Halo : MonoBehaviour
    {
        public static Halo Put(Vector3 at, Color colour, float size)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "Halo";
            DestroyImmediate(go.GetComponent<Collider>());
            go.transform.position = at;
            go.transform.localScale = Vector3.one * size;
            var r = go.GetComponent<Renderer>();
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.material = Kit.I.glow;
            r.material.SetColor("_BaseColor", colour * 1.3f);
            return go.AddComponent<Halo>();
        }

        static readonly List<Halo> all = new();
        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);
        /// Towards somebody looking this way.
        public static void Face(Quaternion turn)
        {
            foreach (var halo in all) halo.transform.rotation = turn;
        }

        void LateUpdate() => transform.rotation = Game.I.Player.Eye.rotation;
    }

    /// A gun lying about, turning in its own light. Walk into it and it's yours.
    public class Found : MonoBehaviour
    {
        const float Reach = 75, Above = 100, Below = -60, Size = 1.4f, Lift = 42;

        /// The last one picked up, and when, for the HUD.
        /// Nothing if it was a heart, or a crate of rockets.
        public static WeaponKind? latest;
        public static float when;
        /// Whether it was hidden.
        public static bool secret, crate;
        /// Or what it opens.
        public static Lock key;
        Lock opens;
        /// What a spare heart adds to your health.
        public const float Spare = 10;
        WeaponKind? gun;
        bool rockets;
        /// The one that stands in for it, if it's one of those.
        string odd;
        Vector3 feet;
        /// The one in Tom Morrow's drawer: where it lies, and whether it's open. Null if you've had it.
        public static Found kept;
        Transform lies;
        public bool shown;

        /// Put away in something, to be found lying there instead of in its own light.
        public void Lay(Transform where)
        {
            lies = where;
            transform.localScale = Vector3.one * (1.4f / Size);
            foreach (var halo in GetComponentsInChildren<Halo>()) Destroy(halo.gameObject);
            GetComponentInChildren<Light>().enabled = false;
        }

        public static Found Rockets(Vector3 feet) => Put(null, feet, null, true);
        public static Found Key(Lock plan, Vector3 at) => Put(null, at, null, false, plan);

        public static Found Put(WeaponKind? gun, Vector3 feet, string odd = null, bool rockets = false, Lock opens = null)
        {
            var found = new GameObject("Found").AddComponent<Found>();
            (found.gun, found.feet, found.odd, found.rockets, found.opens) = (gun, feet, odd, rockets, opens);
            var heart = gun == null && !rockets && opens == null;
            var model = Instantiate(Kit.I.Prop(opens != null ? "Key" + opens.piece : rockets ? "RocketCrate" : "Found" + (gun is not { } kind ? "Heart" : odd ?? kind.ToString())), found.transform);
            model.transform.localScale *= heart ? 3 : Size;
            var warm = opens != null ? new Color(0.45f, 1, 0.5f) : heart ? new Color(1, 0.16f, 0.1f) : new Color(1, 0.7f, 0.35f);
            Halo.Put(feet + Vector3.up * Lift, warm * 0.5f, 110).transform.SetParent(found.transform, true);
            var glow = new GameObject("Glow").AddComponent<Light>();
            glow.transform.SetParent(found.transform, false);
            glow.transform.localPosition = Vector3.up * 30;
            (glow.color, glow.range, glow.intensity) = (warm, 260, Fx.Bright(1.2f));
            found.LateUpdate();
            if (odd == "Homobonus") kept = found;
            return found;
        }

        void LateUpdate()
        {
            if (lies) transform.SetPositionAndRotation(lies.position, lies.rotation);
            else transform.SetPositionAndRotation(feet + Vector3.up * (Lift + 4 * Mathf.Sin(Time.time * 2.2f)), Quaternion.Euler(0, Time.time * 80, 0));
        }

        void FixedUpdate()
        {
            var game = Game.I;
            if (!game.Playing || (lies && !shown)) return;
            var to = game.Player.State.position - feet;
            if (Movement.Flat(to).magnitude > Reach || to.y < Below || to.y > Above) return;
            if (opens != null) Sfx.Play(opens.piece == Piece.Keys ? "Take" : "Squelch");
            else if (rockets)
            {
                if (!game.Weapons.Restock(Weapons.CrateOfRockets)) return; // full up: it'll keep
                Sfx.Play("Take");
            }
            else if (gun is { } kind) game.Weapons.Take(kind, odd);
            else
            {
                game.Health.max += Spare;
                game.Health.Heal(game.Health.max);
                Sfx.Play("Squelch");
            }
            (latest, when, secret, crate, key) = (gun, game.Clock, odd != null || (gun == null && !rockets && opens == null), rockets, opens);
            game.Taken.Add(opens != null ? opens.at : feet);
            if (secret) game.Secrets.Add((game.LevelIndex, feet));
            if (opens != null) game.Got(opens);
            Destroy(gameObject);
        }

        public static string Remark(WeaponKind? gun) => gun switch
        {
            null => "SOMEBODY'S. IT STILL WORKS",
            WeaponKind.Knife => "STILL IN DATE. NO REFUNDS",
            WeaponKind.Revolver when Odd.Used(WeaponKind.Revolver) == "Homobonus" => "THE PATRON SAINT OF BUSINESSMEN. HE'S HOLDING THE MONEY",
            WeaponKind.Revolver when Odd.Used(WeaponKind.Revolver) != null => "IT ISN'T PLUGGED IN. DON'T MENTION IT",
            WeaponKind.Revolver => "THE LAST OWNER ISN'T USING IT",
            WeaponKind.Shotgun when Odd.Used(WeaponKind.Shotgun) == "Harpoon" => "FOR SAVING LIVES, IT SAYS ON THE SIDE",
            WeaponKind.Shotgun when Odd.Used(WeaponKind.Shotgun) == "FlareGun" => "NOBODY CAME BACK FOR IT",
            WeaponKind.Shotgun => "BORROWED FROM A NEIGHBOUR",
            WeaponKind.Rifle => "FELL OUT OF A CONTAINER",
            _ => "PLEASE CONSULT YOUR SAFETY OFFICER BEFORE USE",
        };
    }

    /// The exit's light: a dull red glimmer until the last gate's open, then a throbbing column.
    public class Exit : MonoBehaviour
    {
        const float Height = 2400;

        Material look;
        Light glow;
        bool open;

        public static void Put(Vector3 at)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "Beacon";
            DestroyImmediate(go.GetComponent<Collider>());
            go.transform.position = at + Vector3.up * (Height / 2 + 4);
            var exit = go.AddComponent<Exit>();
            var r = go.GetComponent<Renderer>();
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.material = Kit.I.beacon;
            exit.look = r.material; // its own copy, where `a = b = c` would hand over the shared one
            exit.glow = new GameObject("Glow").AddComponent<Light>();
            exit.glow.transform.position = at + Vector3.up * 60;
            exit.glow.range = 900;
        }

        void LateUpdate()
        {
            if (Game.I.ExitOpen && !open)
            {
                open = true;
                Sfx.Play("Exit", 0.8f);
            }
            // Once you're in, or you're only watching, it's in the way.
            GetComponent<Renderer>().enabled = glow.enabled = !Game.I.Unarmed;
            var throb = 0.75f + 0.45f * Mathf.Max(0, Mathf.Sin(Time.time * 2 * Mathf.PI));
            var to = Movement.Flat(transform.position - Game.I.Player.Eye.position);
            if (to.sqrMagnitude > 1) transform.rotation = Quaternion.LookRotation(to);
            transform.localScale = new Vector3(open ? 330 * throb : 130, Height, 1);
            var colour = open ? new Color(1.9f, 1.05f, 0.4f) * throb : new Color(0.3f, 0.03f, 0.03f);
            look.SetColor("_BaseColor", colour);
            glow.color = open ? new Color(1, 0.65f, 0.3f) : new Color(1, 0.1f, 0.08f);
            glow.intensity = Fx.Bright(open ? 3.5f * throb : 0.5f);
        }
    }
}
