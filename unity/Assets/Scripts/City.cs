using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// What happens in the City: an armoured car in the way, a train to wait for, and the train itself. Why you're there, and
    /// what you've to find first, is in Sealed.
    /// The train never moves, so nobody standing on it has to be carried: the station slides off behind it and the tunnel
    /// goes by, over and over. When it stops, it stops at Head Office, which was somewhere else all along.
    public partial class City : Errand
    {
        public enum Stage { Town, Waiting, Riding, Crashing, Office }
        /// Where somebody belongs, going by where they stand.
        public enum Place { Town, Platform, Train, Rival, Office }

        /// How long you hold the platform, how long the train takes to come in, and how often somebody else comes down.
        public const float Wait = 28, Arrival = 4.5f, Wave = 8;
        const int Together = 4;
        /// The train's speed and how fast it gets there; a piece of tunnel, and how many go round.
        public const float Speed = 1700, Length = 800;
        const float Gather = 520;
        public const int Rings = 14;
        /// A signal: from how far off, how often, how high its foot is over the roof, and what it does to your head.
        const float Ahead = 3400, Every = 4.6f, Foot = 38, Signalled = 25;
        const float Roof = 165;
        /// The other train: how long it takes to draw level.
        const float Level = 3.6f;
        /// The last of it: the brakes, the dark, and coming round.
        const float Braking = 1.9f, Waking = 3.2f, Round = 1.6f;

        public Stage Now { get; private set; }
        /// Underground, where the music's different.
        public bool Below => Game.I.Player.State.position.y < -120;
        /// What you need telling, if anything.
        public string Prompt { get; private set; }

        Transform town, arcade, plaza, station, train, rival, office, tunnel, tower;
        readonly List<Hunter>[] crowd = { new(), new(), new(), new(), new() };
        /// The town this side of the theatre, and the other, and the arcade between them.
        readonly List<Renderer> before = new(), beyond = new(), between = new();
        readonly List<Transform> rings = new(), signals = new();
        Armoured armoured;
        AudioSource noise;
        float since, speed, gone, untilSignal = 1.5f, rivalFor = -1, leaving = -1;
        int woken, passed;
        bool arrived;
        Found more;
        Vector3 safe;

        public static City Begin(Transform root)
        {
            var city = new GameObject("City").AddComponent<City>();
            (city.arcade, city.plaza) = (root.Find("Arcade"), root.Find("Plaza"));
            (city.town, city.station, city.train, city.rival, city.office) = (root.Find("Town"), root.Find("Station"), root.Find("Train"), root.Find("Rival"), root.Find("Office"));
            foreach (var part in new[] { city.train, city.rival, city.office }) part.gameObject.SetActive(false);
            foreach (var hunter in Game.I.Crowd)
            {
                var place = Where(hunter.Feet);
                city.crowd[(int)place].Add(hunter);
                if (place != Place.Town) hunter.Sleep();
            }
            var mouth = new GameObject("Mouth") { layer = World.Layer };
            mouth.transform.SetParent(city.station.Find("Solid"), false);
            mouth.transform.position = V(Levels.Track, Levels.Metro + 200, Levels.PlatformEnd - 10);
            mouth.AddComponent<BoxCollider>().size = new(280, 520, 20);
            foreach (var lamp in city.train.GetComponentsInChildren<Light>(true)) lamp.intensity *= 0.4f; // a low ceiling, close to it
            foreach (var r in city.town.GetComponentsInChildren<Renderer>())
            {
                if (r.bounds.min.z > -Levels.Front - 40) city.beyond.Add(r);
                else if (r.bounds.max.z < -Levels.Shut + 240) city.before.Add(r);
            }
            city.beyond.AddRange(city.plaza.GetComponentsInChildren<Renderer>());
            city.between.AddRange(city.arcade.GetComponentsInChildren<Renderer>());
            city.Dig();
            city.armoured = Armoured.Put(city.town, V(Levels.Gate, 0, Levels.Down + 120));

            // Tom Morrow, in stone, as far as they've got.
            var statue = Instantiate(Kit.I.morrow, V(-500, 100, -7850), Quaternion.Euler(0, 180, 0), city.town);
            statue.transform.localScale *= 3.9f;
            foreach (var r in statue.GetComponentsInChildren<Renderer>())
            {
                var stone = new Material(Kit.I.Picture("Marble")) { mainTextureScale = Vector2.one * 3 };
                var all = r.sharedMaterials;
                for (var i = 0; i < all.Length; i++) all[i] = stone;
                r.sharedMaterials = all;
            }

            city.tower = Instantiate(Kit.I.Prop("Tower"), city.transform).transform;
            Unfog(city.tower);
            city.noise = city.gameObject.AddComponent<AudioSource>();
            city.noise.loop = true;
            city.noise.clip = System.Array.Find(Kit.I.sounds, s => s.name == "Train");
            city.Shutter();
            return city;
        }

        public static Place Where(Vector3 at)
        {
            float x = at.x, z = -at.z;
            return z > Levels.Foot ? Place.Town : z < Levels.Buffers + 700 ? Place.Office : x < Levels.Edge ? Place.Platform : x < Levels.Track + 130 ? Place.Train : Place.Rival;
        }

        /// The tunnel, from the end of the platform on.
        void Dig()
        {
            tunnel = new GameObject("Tunnel").transform;
            for (var i = 0; i < Rings; i++)
            {
                var ring = Instantiate(Kit.I.Prop("Tunnel"), tunnel).transform;
                ring.position = V(Levels.Tunnel, Levels.Metro, Levels.PlatformEnd - Length * (i + 0.5f));
                rings.Add(ring);
                var lamp = new GameObject("Light").AddComponent<Light>();
                lamp.transform.SetParent(ring, false);
                lamp.transform.position = ring.position + new Vector3(-200, 230, 0);
                (lamp.color, lamp.range, lamp.intensity) = (new Color(1, 0.72f, 0.4f), 800, Fx.Bright(5));
            }
        }

        /// Seen from anywhere, whatever the weather: no light on it but its own, and no fog.
        static void Unfog(Transform thing)
        {
            foreach (var r in thing.GetComponentsInChildren<Renderer>())
            {
                var looks = r.sharedMaterials;
                for (var i = 0; i < looks.Length; i++)
                {
                    var plain = new Material(Kit.I.paper);
                    plain.SetTexture("_BaseMap", looks[i].GetTexture("_BaseMap"));
                    plain.SetColor("_BaseColor", looks[i].name.Contains("glow") ? new Color(1.7f, 1.25f, 0.7f) : new Color(0.15f, 0.16f, 0.25f));
                    looks[i] = plain;
                }
                r.sharedMaterials = looks;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }

        /// Where things have got to.
        public Place Here => Now switch { Stage.Town => Place.Town, Stage.Waiting => Place.Platform, Stage.Office => Place.Office, _ => Place.Train };
        public bool Blocked => armoured && armoured.Alive;

        /// Back to somewhere you'd got to, with everything that had happened by then.
        public void Resume(Vector3 at, bool blocked)
        {
            if (!blocked && armoured) armoured.Wreck(true);
            var place = Where(at);
            if (place >= Place.Train) Skip(place == Place.Office ? Stage.Office : Stage.Riding);
            if (place == Place.Office) Crash(Game.I.Player);
            Game.I.Player.Place(at);
            safe = at;
        }

        List<Hunter> Of(Place place) => crowd[(int)place];

        void Go(Stage stage)
        {
            Now = stage;
            since = 0;
        }

        // ---- the game's turn ----

        public override void Tick(float dt)
        {
            base.Tick(dt);
            since += dt;
            Prompt = null;
            if (Cheats.Free && Blocked) armoured.Wreck();
            var player = Game.I.Player;
            var at = player.State.position;
            switch (Now)
            {
                case Stage.Town:
                    Close(dt, at);
                    if (Has(Sealed) && Blocked && Reading == null && Vector3.Distance(at, armoured.Feet) < 1100)
                        Prompt = !Game.I.Weapons.Has(WeaponKind.Launcher) ? "IT'S ARMOURED. THE POLICE KEEP SOMETHING FOR THAT. THEIR STATION'S IN THE ARCADE" : Game.I.Weapons.Rockets > 0 ? "IT'S ARMOURED. YOU AREN'T, BUT YOU'VE GOT A ROCKET" : "THERE ARE MORE ROCKETS IN THE POLICE VAN";
                    // There's no other way past it, so the van never runs out.
                    if (Blocked && !more && Game.I.Weapons.Has(WeaponKind.Launcher) && Game.I.Weapons.Rockets == 0) more = Found.Rockets(V(-160, 0, -8370));
                    if (at.y < Levels.Metro + 60) Go(Stage.Waiting);
                    break;
                case Stage.Waiting:
                    Hold(at);
                    break;
                case Stage.Riding:
                    Ride(player, at, dt);
                    break;
                case Stage.Crashing:
                    Crash(player);
                    break;
                case Stage.Office:
                    Game.I.Dark = Mathf.Clamp01(1.2f - since / Round);
                    Rise(dt, at);
                    break;
            }
        }

        /// The platform: they come down in fours, and then so does the train.
        void Hold(Vector3 at)
        {
            var waves = Of(Place.Platform);
            while (woken < waves.Count && since > 2 + Wave * (woken / Together)) waves[woken++].Rouse(true);
            if (since > Wait - Arrival && !train.gameObject.activeSelf)
            {
                train.gameObject.SetActive(true);
                Sfx.Play("Brakes", 0.7f, 0.03f, Arrival - 2.2f);
            }
            if (!arrived && since >= Wait)
            {
                arrived = true;
                train.position = Vector3.zero;
                Physics.SyncTransforms();
                Sfx.Play("Chime");
            }
            // On the line: once it's in, it's in the way.
            if (at.y < Levels.Metro - 34) Back(V(-420, Levels.Metro + 1, Mathf.Clamp(-at.z, Levels.PlatformEnd + 100, Levels.Tail - 100)), train.gameObject.activeSelf ? 40 : 15);
            Prompt = !arrived ? $"THE LAST TRAIN  0:{Mathf.CeilToInt(Wait - since):00}" : "ALL ABOARD. IN AT THE BACK";
            if (arrived && at.z > -Levels.Tail + 60 && Mathf.Abs(at.x - Levels.Track) < 118 && at.y > Levels.Metro - 5) Depart();
        }

        void Depart()
        {
            Go(Stage.Riding);
            foreach (var place in new[] { Place.Town, Place.Platform }) foreach (var hunter in Of(place)) hunter.Leave();
            foreach (var hunter in Of(Place.Train)) if (hunter.Feet.y < Levels.Metro + 100) hunter.Rouse(false);
            foreach (var part in new[] { town, arcade, plaza }) part.gameObject.SetActive(false);
            station.Find("Solid").gameObject.SetActive(false);
            var door = new GameObject("Metal") { layer = World.Layer };
            door.transform.SetParent(train, false);
            door.transform.position = Levels.Aboard(0, 0, 70, -362);
            door.AddComponent<BoxCollider>().size = new(260, 140, 8);
            Game.I.Player.Home = safe = Levels.Aboard(0, 0, 1, -300);
            Sfx.Play("Chime");
            Sfx.Play("Groan", 0.7f);
            Game.I.Player.Shake(0.7f);
            if (noise.clip) noise.Play();
        }

        void Ride(Player player, Vector3 at, float dt)
        {
            float into = at.z + Levels.Carriage(0) + Levels.Pitch / 2, up = at.y - Levels.Metro;
            var car = Mathf.Clamp(Mathf.FloorToInt(into / Levels.Pitch), 0, 5);
            var roof = up > 140;
            if (up < -34) Back(safe, 20);
            else if (player.State.onGround && Mathf.Abs(at.x - Levels.Track) < 112 && up > -4) safe = at + Vector3.up;

            if (roof) Signal(player, at, dt);
            else if (car == 2 && at.z > -Levels.Carriage(2)) Prompt = "LOCKED. THERE'S A HATCH OVER THE MAILBAGS";
            if (roof && rivalFor < 0)
            {
                rivalFor = 0;
                foreach (var hunter in Of(Place.Train)) hunter.Rouse(true);
                rival.gameObject.SetActive(true);
                Sfx.Play("Brakes", 0.35f);
            }
            var others = Of(Place.Rival);
            if (rivalFor >= 0 && leaving < 0)
            {
                var before = rivalFor;
                rivalFor += dt;
                if (before < Level && rivalFor >= Level) foreach (var hunter in others) hunter.Rouse(true);
                var over = at.x > Levels.Track + 128 && up > 100; // it waits for you to get off
                if (rivalFor > Level + 1 && !over && (others.TrueForAll(h => !h.Alive) || (car >= 4 && !roof)))
                {
                    leaving = 0;
                    foreach (var hunter in others) hunter.Leave();
                }
            }
            if (car < 5) return;
            Prompt = "THE DRIVER'S GONE. THAT'S A DEAD MAN'S HANDLE";
            if (Vector3.Distance(at, Levels.Aboard(5, 30, 0, 60)) > 62) return;
            Go(Stage.Crashing);
            Sfx.Play("Clank");
            Sfx.Play("Brakes");
        }

        /// Something low, coming the other way, just when there's a view.
        void Signal(Player player, Vector3 at, float dt)
        {
            if ((untilSignal -= dt) <= 0 && at.z < -Levels.Carriage(4) - 420)
            {
                untilSignal = Every;
                var signal = Instantiate(Kit.I.Prop("LowSignal"), tunnel).transform;
                signal.position = new(Levels.Track, Levels.Metro + Roof + Foot, at.z + Ahead);
                signals.Add(signal);
            }
            var low = Levels.Metro + Roof + Foot;
            for (var i = signals.Count - 1; i >= 0; i--)
            {
                var signal = signals[i];
                var before = signal.position.z;
                signal.position += Vector3.back * (speed * dt);
                if (before > at.z && before - at.z < speed * 1.5f && passed < 4) Prompt = "SIGNAL. SLIDE UNDER IT";
                if (before > at.z && signal.position.z <= at.z)
                {
                    passed++;
                    Sfx.Play("Whoosh", 0.9f);
                    if (Struck(at.y, player.State.sliding, at.x - Levels.Track, low))
                    {
                        Game.I.HurtPlayer(Signalled, "LOW SIGNAL");
                        player.Shove(new Vector3(0, 120, -620));
                        player.Shake(1.2f);
                        Sfx.Play("Clobber");
                        Sfx.Play("Clank");
                    }
                }
                if (signal.position.z > at.z - 1500) continue;
                Destroy(signal.gameObject);
                signals.RemoveAt(i);
            }
        }

        /// Whether a signal whose foot is at `low` takes your hat off, or more.
        public static bool Struck(float feet, bool sliding, float across, float low) => Mathf.Abs(across) < 150 && feet < low + 150 && feet + (sliding ? 34 : 66) > low;

        /// Off the line, and put back where you should be.
        void Back(Vector3 to, float hurt)
        {
            Game.I.HurtPlayer(hurt, "DIDN'T MIND THE GAP");
            var player = Game.I.Player;
            var home = safe;
            player.Place(to, player.Yaw);
            if (Now == Stage.Riding) player.Home = home;
            Sfx.Play("Clank");
            Hunter.Shout("MIND THE GAP", true);
        }

        /// It has brakes. It hasn't room for them.
        void Crash(Player player)
        {
            player.Shake(0.5f + since * 0.5f);
            Game.I.Dark = since < Braking ? 0 : 1;
            if (since >= Braking && since - Time.fixedDeltaTime < Braking)
            {
                Sfx.Play("Boom");
                Sfx.Play("Clank");
                Sfx.Play("Groan", 1, 0.05f, 0.4f);
                noise.Stop();
            }
            if (since < Waking) return;
            foreach (var place in new[] { Place.Train, Place.Rival }) foreach (var hunter in Of(place)) hunter.Leave();
            foreach (var part in new[] { train, rival, station, tunnel }) part.gameObject.SetActive(false);
            office.gameObject.SetActive(true);
            Physics.SyncTransforms();
            foreach (var hunter in Of(Place.Office)) hunter.Rouse(false);
            player.Sway = 0;
            noise.Stop();
            player.Place(V(30, Levels.OfficeFloor + 1, Levels.Buffers - 210));
            player.Shake(0.8f);
            Go(Stage.Office);
        }

        /// Dev and tests: straight to a stage, whoever's alive.
        public void Skip(Stage to)
        {
            if (to == Stage.Waiting)
            {
                Game.I.Player.Place(V(Levels.Gate, Levels.Metro + 1, Levels.Foot - 200));
                return;
            }
            if (Now < Stage.Riding)
            {
                train.gameObject.SetActive(true);
                train.position = Vector3.zero;
                arrived = true;
                Depart();
                Game.I.Player.Place(safe);
                speed = Speed;
            }
            if (to != Stage.Office) return;
            Go(Stage.Crashing);
            since = Waking;
        }

        // ---- every frame ----

        void Update()
        {
            if (!Game.I.Playing) return;
            var dt = Time.deltaTime;
            if (Now == Stage.Waiting && train.gameObject.activeSelf && !arrived)
            {
                var left = Mathf.Clamp01((Wait - since) / Arrival);
                train.position = Vector3.forward * (6500 * left * left);
                Game.I.Player.Shake(0.25f);
            }
            var riding = Now is Stage.Riding or Stage.Crashing;
            if (!riding) return;
            speed = Now == Stage.Riding ? Mathf.MoveTowards(speed, Speed, Gather * dt) : Mathf.MoveTowards(speed, 500, 700 * dt);
            gone += speed * dt;
            if (station.gameObject.activeSelf)
            {
                station.position = Vector3.back * gone;
                if (gone > 9000) station.gameObject.SetActive(false);
            }
            foreach (var ring in rings)
            {
                var at = ring.position + Vector3.back * (speed * dt);
                if (at.z < -Levels.Tail - 3000) at.z += Rings * Length;
                ring.position = at;
            }
            if (rival.gameObject.activeSelf)
            {
                var behind = Mathf.Clamp01(1 - rivalFor / Level);
                var off = -5200 * behind * behind;
                if (leaving >= 0) off = 700 * (leaving += dt) * leaving;
                rival.position = Vector3.forward * off;
                if (off > 7000) rival.gameObject.SetActive(false);
            }
            var player = Game.I.Player;
            var t = Time.time;
            player.Sway = (0.7f * Mathf.Sin(t * 1.9f) + 0.4f * Mathf.Sin(t * 3.1f + 1)) * (speed / Speed) * Mathf.Cos(player.Yaw) * Settings.Shake.Value;
            player.Shake(0.13f * speed / Speed);
            noise.volume = 0.5f * speed / Speed * Settings.Effects.Value;
            noise.pitch = 0.7f + 0.3f * speed / Speed;
        }

        void LateUpdate()
        {
            // Too far off to draw where it is: smaller and nearer, in the same direction, until it isn't.
            const float Near = 4500, Big = 1.5f;
            var eye = Game.I.Player.Eye.position;
            if (Now < Stage.Riding) Hide(eye.z, eye.y < Levels.Metro + 200);
            tower.gameObject.SetActive(Now == Stage.Town && eye.y > -150);
            var there = Levels.Before(0, Levels.PlazaDeep + 62);
            var far = Vector3.Distance(eye, there);
            var share = Mathf.Min(1, Near / far);
            tower.SetPositionAndRotation(eye + (there - eye) * share, Quaternion.Euler(0, -90, 0));
            tower.localScale = Vector3.one * (share * Mathf.Lerp(1, Big, Mathf.InverseLerp(Levels.PlazaDeep, Near, far))); // no bigger than it is by the time there's a door to go with it
        }

        /// The theatre stands between the street and the square, so there's never a need to draw both, until the arcade's open.
        void Hide(float z, bool under)
        {
            var open = Has(Sealed);
            foreach (var (all, wanted) in new[] { (before, z < -Levels.Shut + (open ? 3400 : 1300) && !under), (beyond, z > -Levels.Shut + (open ? -2000 : 400) && !under), (between, open && z > -Levels.Shut - 2000 && !under) })
                if (all.Count > 0 && all[0] && all[0].enabled != wanted) foreach (var r in all) if (r) r.enabled = wanted;
        }

        void OnDisable()
        {
            if (Game.I && Game.I.Player) Game.I.Player.Sway = 0;
        }
    }

    /// The armoured car across the station steps. Bullets hardly mark it. A rocket does.
    public class Armoured : Target
    {
        /// What of a bullet gets through, how far it sees, how long it takes to aim, and what it fires.
        const float Full = 480, Through = 0.1f, Sight = 1500, Aiming = 0.9f, Again = 2.4f, Gap = 0.09f, Worth = 8;
        const int Burst = 8;
        static readonly Vector3 Muzzle = new(0, 84, 46);

        float health = Full, windup = -1, cooldown = 1.5f, untilShot;
        int left;
        Light warning;
        Transform look;
        Collider way;
        readonly List<Transform> barriers = new();

        public override bool Alive => health > 0;
        public override Vector3 Feet => transform.position;

        public static Armoured Put(Transform root, Vector3 at)
        {
            var go = new GameObject("Armoured");
            go.transform.SetParent(root, false);
            go.transform.SetPositionAndRotation(at, Quaternion.Euler(0, 180, 0));
            var car = go.AddComponent<Armoured>();
            car.half = new Vector3(56, 54, 110);
            car.look = Instantiate(Kit.I.Prop("Armoured"), go.transform).transform;
            car.Block(go.transform, new(0, 33, 0), new(100, 66, 206));
            car.way = car.Block(go.transform, new(0, 300, -96), new(420, 600, 16));
            foreach (var s in new[] { -1, 1 })
            {
                var barrier = Instantiate(Kit.I.Prop("Barrier"), root).transform;
                barrier.SetPositionAndRotation(at + new Vector3(s * 124, 0, 40), Quaternion.Euler(0, s * 8, 0) * barrier.rotation);
                car.barriers.Add(barrier);
            }
            car.warning = new GameObject("Warning").AddComponent<Light>();
            car.warning.transform.SetParent(go.transform, false);
            car.warning.transform.localPosition = Muzzle + Vector3.forward * 10;
            (car.warning.color, car.warning.range, car.warning.intensity) = (new Color(1, 0.45f, 0.12f), 420, 0);
            return car;
        }

        Collider Block(Transform on, Vector3 at, Vector3 size)
        {
            var go = new GameObject("Metal") { layer = World.Layer };
            go.transform.SetParent(on, false);
            go.transform.localPosition = at;
            var box = go.AddComponent<BoxCollider>();
            box.size = size;
            return box;
        }

        public override void Damage(float amount, Vector3 direction, Wound wound)
        {
            if (!Alive) return;
            health -= amount * (wound == Wound.Blast ? 1 : Through);
            if (wound != Wound.Blast)
            {
                Fx.I.Dust(Middle - direction * 60 + Random.insideUnitSphere * 25, -direction, true);
                Sfx.At("Clank", Middle, 0.5f);
            }
            if (!Alive) Wreck();
        }

        /// Up it goes, over to one side, and the way's clear. `before`: it already had.
        public void Wreck(bool before = false)
        {
            health = 0;
            warning.intensity = 0;
            foreach (var bit in GetComponentsInChildren<Collider>()) Destroy(bit.gameObject);
            Destroy(look.gameObject);
            look = Instantiate(Kit.I.Prop("ArmouredDead"), transform).transform;
            transform.SetPositionAndRotation(transform.position + new Vector3(-190, 0, -70), Quaternion.Euler(0, 236, 0));
            Block(transform, new(0, 33, 0), new(100, 66, 206));
            if (!before)
            {
                Fx.I.Explosion(Middle, 420);
                Fx.I.Explosion(Middle + Vector3.up * 60, 260);
                Sfx.At("Boom", Middle, 1);
                Sfx.Play("Thud");
                Game.I.Player.Shake(1.3f);
                Game.I.Player.Refill();
            }
            foreach (var barrier in barriers) barrier.SetPositionAndRotation(barrier.position + new Vector3(barrier.position.x > transform.position.x + 200 ? 90 : -40, 4, -150), Quaternion.Euler(84, 40, 0) * barrier.rotation);
            Physics.SyncTransforms();
        }

        void FixedUpdate()
        {
            if (!Game.I.Playing || !Alive) return;
            var dt = Time.fixedDeltaTime;
            var player = Game.I.Player;
            var muzzle = transform.TransformPoint(Muzzle);
            var sees = Vector3.Distance(muzzle, player.EyePosition) < Sight && World.Clear(muzzle, player.EyePosition);
            if (left > 0 && (untilShot -= dt) <= 0)
            {
                left--;
                untilShot = Gap;
                var chest = player.State.position + Vector3.up * 36;
                chest += player.State.velocity * (Vector3.Distance(muzzle, chest) / Slug.Speed * 0.6f);
                Slug.Fire(muzzle, ((chest - muzzle).normalized + Random.insideUnitSphere * 0.045f).normalized, Worth);
                Fx.I.Flash(muzzle, new Color(1, 0.6f, 0.25f), 420, 0.08f, 1.6f);
                Sfx.At("Rifle", muzzle);
            }
            if (windup >= 0)
            {
                windup += dt;
                warning.intensity = Fx.Bright(1.6f * windup / Aiming);
                if (windup < Aiming) return;
                (windup, cooldown, warning.intensity) = (-1, Again, 0);
                if (sees) left = Burst;
            }
            else if (sees && left == 0 && (cooldown -= dt) <= 0) windup = 0;
        }
    }
}
