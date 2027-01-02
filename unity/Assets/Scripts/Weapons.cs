using System.Collections.Generic;
using UnityEngine;

namespace PumpDump
{
    /// Weapons hidden in the levels, each a stand-in for one of the usual ones. Find one and it's yours for good, in this
    /// run and the next, to swap for the usual one whenever you like.
    public static class Odd
    {
        /// What its models, poses and sounds go by, and what it stands in for. Players' saves go by the order.
        public static readonly (string name, WeaponKind kind)[] All = { ("Harpoon", WeaponKind.Shotgun), ("NailGun", WeaponKind.Revolver), ("FlareGun", WeaponKind.Shotgun), ("Complaint", WeaponKind.Knife), ("Homobonus", WeaponKind.Revolver) };

        /// On its own, so it's only read once somebody asks: the list above is wanted before Unity lets anyone at the saves.
        static class Saved
        {
            public static int found = Kept("OddFound"), used = Kept("OddUsed");

            /// A scripted run (see Dev) neither has the player's nor changes them.
            static int Kept(string key) => Dev.Running ? 0 : PlayerPrefs.GetInt(key);
        }

        /// Where it comes in the list; -1 for null.
        public static int Index(string odd) => System.Array.FindIndex(All, o => o.name == odd);
        public static WeaponKind Of(string odd) => All[Index(odd)].kind;
        public static bool Found(string odd) => (Saved.found >> Index(odd) & 1) == 1;

        /// The one that's standing in for it, or null.
        public static string Used(WeaponKind kind)
        {
            for (var i = 0; i < All.Length; i++) if (All[i].kind == kind && (Saved.used >> i & 1) == 1) return All[i].name;
            return null;
        }

        /// After the usual one, each of its stand-ins you've found, and round again.
        public static string Next(WeaponKind kind)
        {
            for (var i = Index(Used(kind)) + 1; i < All.Length; i++) if (All[i].kind == kind && (Saved.found >> i & 1) == 1) return All[i].name;
            return null;
        }

        public static void Find(string odd)
        {
            Saved.found |= 1 << Index(odd);
            Use(Of(odd), odd);
        }

        /// `odd`: null for the usual one.
        public static void Use(WeaponKind kind, string odd)
        {
            for (var i = 0; i < All.Length; i++) if (All[i].kind == kind) Saved.used &= ~(1 << i);
            if (odd != null && Found(odd)) Saved.used |= 1 << Index(odd);
            if (Dev.Running) return;
            PlayerPrefs.SetInt("OddFound", Saved.found);
            PlayerPrefs.SetInt("OddUsed", Saved.used);
        }
    }

    /// The player's weapons. Guns are instant rays, except the launcher; F slashes whatever is out.
    /// Held shows them.
    public class Weapons
    {
        /// Rockets: what comes with the launcher, what's in a crate of them, and as many as you can carry. All in all,
        /// with whichever's in it.
        public const int FirstRockets = 4, CrateOfRockets = 2, MostRockets = 8;
        /// Seconds to bring a weapon up.
        public const float SwitchTime = 0.25f;
        /// And the saw, whose cord wants pulling: that long in all, and that far through it catches.
        const float SawTime = 0.95f, Catches = 0.5f;
        /// How far off anybody can hear it.
        const float Heard = 1000, Shot = 1500, Hushed = 700, Boom = 2400;
        /// How far a bent bullet turns onto its target, and a pellet: the spread tightens, it doesn't vanish.
        const float BulletPull = 1, PelletPull = 0.5f;
        /// The heart's aim assist steers rockets too: this many times its angle, at this rate per degree.
        const float RocketCone = 4, RocketTurn = 0.12f;
        /// Where bullets seem to come from, relative to the eye.
        static Vector3 Muzzle => new(Settings.Side switch { Side.Right => 7, Side.Centre => 0, _ => -7 }, -5, 28);
        /// Which way the spent cases go.
        static int Out => Settings.Side == Side.Left ? -1 : 1;

        public WeaponKind current;
        readonly bool[] owned = new bool[5];
        /// The usual five, then their stand-ins.
        readonly Gun[] guns = System.Array.ConvertAll(new int[5 + Odd.All.Length], _ => new Gun());
        /// Seconds since: the weapon came out, a slash began, a shot, a hit, a kill.
        public float drawnFor, sinceSwing = 9, sinceShot = 9, sinceHit = 9, sinceKill = 9;
        float meleeCooldown;
        /// How fast the saw's going, 0..1, and how long until its next bite. `biting`: there's something in the way of it.
        public float revs;
        float untilBite;
        public bool biting;
        /// The slash has landed, or never will.
        bool struck = true;
        int shots;

        /// What you've got by the start of a level.
        public Weapons(int level)
        {
            for (var kind = WeaponKind.Knife; kind <= WeaponKind.Launcher; kind++)
                if (owned[(int)kind] = Levels.Carried(kind, level)) current = kind;
            if (Has(WeaponKind.Shotgun)) current = WeaponKind.Shotgun;
            if (level != Levels.Training) (Tube.loaded, Tube.spare) = Has(WeaponKind.Launcher) ? (1, FirstRockets - 1) : (0, 0);
        }

        /// What somebody had, to have it again.
        [System.Serializable]
        public class Kept
        {
            public WeaponKind current;
            public bool[] owned;
            public int[] loaded, spare;
        }

        public Kept Keep() => new() { current = current, owned = (bool[])(kept ?? owned).Clone(), loaded = System.Array.ConvertAll(guns, g => g.loaded), spare = System.Array.ConvertAll(guns, g => g.spare) };

        public Weapons(Kept had)
        {
            current = had.current;
            had.owned.CopyTo(owned, 0);
            // There may be more to have than there was then.
            for (var i = 0; i < Mathf.Min(guns.Length, had.loaded.Length); i++) (guns[i].loaded, guns[i].spare) = (had.loaded[i], had.spare[i]);
        }

        Gun Tube => guns[(int)WeaponKind.Launcher];
        /// How many rockets you've got, counting the one that's in it.
        public int Rockets => Tube.spare == Gun.Endless ? Gun.Endless : Tube.spare + Tube.loaded;

        /// More of them, as far as you can carry. Returns whether there was room.
        public bool Restock(int rockets)
        {
            var more = Mathf.Min(rockets, MostRockets - Rockets);
            if (more <= 0) return false;
            Tube.spare += more;
            return true;
        }

        /// Everything but the knife, in a cupboard somewhere. Nobody asked about the knife. It's kept as yours all the same.
        bool[] kept;
        public void Confiscate()
        {
            kept = (bool[])owned.Clone();
            System.Array.Clear(owned, 0, owned.Length);
            owned[(int)WeaponKind.Knife] = true;
            Draw(WeaponKind.Knife);
        }

        public void Return()
        {
            if (kept == null) return;
            kept.CopyTo(owned, 0);
            kept = null;
            Sfx.Play("Take");
            if (!Game.I.Heart.held) Draw(Has(WeaponKind.Shotgun) ? WeaponKind.Shotgun : WeaponKind.Knife);
        }

        public bool Has(WeaponKind kind) => owned[(int)kind];

        /// Found one, or the `odd` one that stands in for it: it goes straight into your hands, unless they're full of heart.
        public void Take(WeaponKind kind, string odd = null)
        {
            if (odd != null) Odd.Find(odd);
            else Odd.Use(kind, null);
            owned[(int)kind] = true;
            if (kind == WeaponKind.Launcher) Restock(FirstRockets);
            Sfx.Play("Take");
            if (!Game.I.Heart.held) Draw(kind);
        }

        void Draw(WeaponKind kind)
        {
            Gun.reloading = -1;
            current = kind;
            drawnFor = 0;
        }

        /// The next weapon you've got, going up or down the list.
        WeaponKind Beside(int step)
        {
            var i = (int)current;
            do i = (i + step + 5) % 5; while (!owned[i]);
            return (WeaponKind)i;
        }

        public Gun Gun => guns[Odd.Used(current) is { } odd ? 5 + Odd.Index(odd) : (int)current];
        MeleeTuning Blade => Game.I.Upgrades.Knife(Kit.I.weapons);
        /// Seconds for a slash to play out.
        public float SwingTime => Blade.swing;
        public bool Swinging => sinceSwing < SwingTime;
        public bool Sawing => current == WeaponKind.Knife && Odd.Used(current) == "Complaint";
        public float DrawTime => Sawing ? SawTime : SwitchTime;
        /// How far through starting it you are, or nothing if you aren't.
        public float? Starting => Sawing && drawnFor < SawTime ? drawnFor / SawTime : null;
        public bool Running => Sawing && drawnFor > SawTime * Catches;
        bool Nailing => Odd.Used(current) == "NailGun";
        bool Flaring => Odd.Used(current) == "FlareGun";
        bool Whaling => Odd.Used(current) == "Harpoon";
        bool Trading => Odd.Used(current) == "Homobonus";

        public static string Name(WeaponKind kind, Upgrades upgrades = null) => Odd.Used(kind) switch { "Complaint" => "THE COMPLAINT", "NailGun" => "NAIL GUN", "FlareGun" => "FLARE GUN", "Harpoon" => "HARPOON GUN", "Homobonus" => "HOMOBONUS", _ => kind switch
        {
            WeaponKind.Knife => "RITUAL KNIFE", WeaponKind.Revolver => "PYTHON", WeaponKind.Shotgun => upgrades != null && upgrades.Has(kind, 1) ? "LIBERATOR" : "MODEL 311", WeaponKind.Rifle => "GALIL", _ => upgrades != null && upgrades.Has(kind, 1) ? "M202" : "RPG-7",
        } };

        /// Which model shows it.
        public static string Model(WeaponKind kind, Upgrades upgrades)
        {
            if (Odd.Used(kind) is { } odd) return odd;
            var big = upgrades.Has(kind, 1);
            return kind switch
            {
                WeaponKind.Knife => big ? "KnifeGrand" : "Knife",
                WeaponKind.Revolver => "Revolver",
                WeaponKind.Shotgun => big ? "ShotgunQuad" : "Shotgun",
                WeaponKind.Rifle => big ? "RifleBig" : "Rifle",
                _ => big ? "LauncherQuad" : "Launcher",
            };
        }

        /// Rounds per reload, shot interval and reload time, with upgrades and the heart's help. Zeros for the knife.
        public (int magazine, float interval, float reload) Rules(WeaponKind kind)
        {
            var game = Game.I;
            var tuning = Kit.I.weapons;
            var gun = game.Upgrades.Gun(tuning, kind);
            if (gun != null) return (gun.magazine, gun.interval / game.Boosts.attack, gun.reloadTime * game.Boosts.reload);
            return kind == WeaponKind.Launcher ? (tuning.launcher.magazine, tuning.launcher.interval / game.Boosts.attack, tuning.launcher.reloadTime * game.Boosts.reload) : default;
        }

        /// Leaves the other hand free for your heart.
        public static bool OneHanded(WeaponKind kind) => kind == WeaponKind.Revolver && Odd.Used(kind) is null or "Homobonus";
        /// Until the other hand has let go of the loader, or the slide.
        public bool Loading => Gun.Reloading && Gun.reloading < (Trading ? 0.92f : 0.72f) * Rules(current).reload;

        /// What's being asked for, or what's out already.
        public WeaponKind Wanted()
        {
            var wanted = current;
            for (var i = 0; i < 5; i++) if (owned[i] && GameInput.Pressed(Act.Weapon1 + i)) wanted = (WeaponKind)i;
            if (GameInput.Pressed(Act.Next)) wanted = Beside(1);
            if (GameInput.Pressed(Act.Previous)) wanted = Beside(-1);
            return wanted;
        }

        public void Tick(float dt)
        {
            var game = Game.I;
            var wanted = Wanted();
            if (wanted != current)
            {
                Draw(wanted);
                Sfx.Play("Draw");
            }
            else if (GameInput.Pressed(Act.Swap) && Odd.Next(current) != Odd.Used(current) && !game.Heart.held && !Swinging)
            {
                Draw(current);
                Odd.Use(current, Odd.Next(current));
                Sfx.Play("Draw");
            }
            var caught = Running;
            drawnFor += dt;
            if (Running && !caught) Sfx.Play("SawStart");
            sinceSwing += dt * game.Boosts.attack;
            sinceShot += dt;
            sinceHit += dt;
            sinceKill += dt;
            meleeCooldown = Mathf.Max(meleeCooldown - dt * game.Boosts.attack, 0);
            // Hands full of heart.
            if (game.Heart.held && !game.Both)
            {
                struck = true;
                drawnFor = 0; // and it'll want starting again
                revs = 0;
                return;
            }

            // Or one of them, for a moment.
            var ready = drawnFor >= DrawTime && !(game.Heart.Quick && !game.Heart.beside);
            var pressed = GameInput.Pressed(Act.Fire);
            if (((GameInput.Pressed(Act.Melee) && !game.Heart.Quick) || (current == WeaponKind.Knife && !Sawing && pressed && ready)) && meleeCooldown <= 0 && !Swinging) Slash();
            if (!struck && sinceSwing >= Blade.lands) Strike();
            Saw(ready && !Swinging && GameInput.Held(Act.Fire), dt);
            if (current == WeaponKind.Knife) return;

            var (magazine, interval, reload) = Rules(current);
            var gun = game.Upgrades.Gun(Kit.I.weapons, current);
            var trigger = ready && !Swinging && (gun is { automatic: true } ? GameInput.Held(Act.Fire) || pressed : pressed);
            if (trigger && current == WeaponKind.Launcher && Rockets == 0) Sfx.Play("Click");
            var before = Gun.reloading;
            var events = Gun.Tick(trigger, GameInput.Pressed(Act.Reload), magazine, interval, reload, dt);
            // What the hands are doing is heard, and felt in the view, as it lands.
            if (Gun.Reloading)
                foreach (var blow in Held.Blows(Model(current, game.Upgrades)))
                {
                    var at = blow.at * reload;
                    if (before >= at || Gun.reloading < at) continue;
                    Sfx.Play((Whaling ? "Launcher" : Nailing || Trading ? Odd.Used(current) : current.ToString()) + blow.sound);
                    game.Player.Kick(blow.knock);
                    if (blow.empty && !Nailing && !Trading && !Whaling && current is (WeaponKind.Revolver or WeaponKind.Shotgun)) Empty(magazine);
                }
            if (!events.fired) return;

            shots++;
            sinceShot = 0;
            game.Noise(current == WeaponKind.Launcher ? Boom : Nailing || Whaling ? Hushed : Shot);
            var eye = game.Player.Eye;
            game.Player.Kick(current switch { WeaponKind.Revolver => Nailing ? 0.3f : Trading ? 0.5f : 0.9f, WeaponKind.Shotgun => 1.4f, WeaponKind.Rifle => 0.25f, _ => 1.2f });
            if (!Nailing) Fx.I.Flash(eye.TransformPoint(Muzzle), new Color(1, 0.68f, 0.32f), 700, 0.09f, current == WeaponKind.Rifle || Trading ? 1.3f : 2.2f);
            if (current == WeaponKind.Launcher) Launch(eye);
            else if (Flaring) Light(eye, gun);
            else if (Whaling) Cast(eye, gun);
            else Shoot(eye, gun);
            // Boomstick: every shot throws you backwards.
            if (current == WeaponKind.Shotgun && game.Upgrades.Has(current, 2)) game.Player.Shove(-eye.forward * Upgrades.BoomstickShove);
        }

        /// Spent cases, flung out.
        void Empty(int count)
        {
            var eye = Game.I.Player.Eye;
            for (var i = 0; i < count; i++)
            {
                Fx.I.Casing(current == WeaponKind.Shotgun ? "ShellCase" : "Casing", eye.TransformPoint((8 + i) * Out, -12, 18), eye.right * Out * Random.Range(40, 130) + Vector3.up * Random.Range(110, 210) + Game.I.Player.State.velocity);
                Sfx.Play(current == WeaponKind.Shotgun ? "Shell" : "Brass", 0.6f, 0.15f, 0.4f + i * 0.07f);
            }
        }

        void Slash()
        {
            meleeCooldown = Blade.interval;
            sinceSwing = 0;
            struck = false;
            Sfx.Play(Odd.Used(WeaponKind.Knife) != null ? "Heave" : "Swish");
        }

        /// It goes for as long as you hold it, and everybody for a long way round knows about it.
        void Saw(bool held, float dt)
        {
            revs = Mathf.MoveTowards(revs, held ? 1 : 0, dt * (held ? 5 : 3));
            biting &= held;
            if (!held || revs < 0.8f || (untilBite -= dt * Game.I.Boosts.attack) > 0) return;
            var game = Game.I;
            var teeth = game.Upgrades.Knife(Kit.I.weapons, true);
            untilBite = teeth.interval;
            game.Noise(Heard);
            biting = Reach(teeth, out var wall);
            if (biting)
            {
                game.Player.Shake(0.12f);
                if (Random.value < 0.35f) Sfx.Play("Squelch", 0.6f, 0.2f);
                Drink(teeth.interval / Kit.I.weapons.knife.interval);
            }
            else if (wall is { } hit)
            {
                biting = true;
                Fx.I.Dust(hit.point, hit.normal, true);
                game.Player.Kick(0.12f);
            }
        }

        /// Bloodletter: every hit feeds you.
        static void Drink(float share)
        {
            var game = Game.I;
            if (!game.Upgrades.Has(WeaponKind.Knife, 2)) return;
            game.Health.Heal(Upgrades.BloodletterHeal * share);
            game.Heart.Add(Upgrades.BloodletterBlood * share);
        }

        /// Everybody in front of you and near enough gets it. If that's nobody, whatever wall there is.
        bool Reach(MeleeTuning knife, out Hit? wall)
        {
            var game = Game.I;
            var eye = game.Player.Eye;
            var hit = false;
            for (var i = Target.All.Count - 1; i >= 0; i--)
            {
                var target = Target.All[i];
                if (!target.Alive) continue;
                // The nearest point of it, so big things are easier to hit.
                var to = target.Nearest(eye.position) - eye.position;
                if (to.magnitude > knife.reach || (to.magnitude > 1 && Vector3.Angle(eye.forward, to) > knife.arc / 2)) continue;
                Damage(target, knife.damage * game.Boosts.damage, eye.forward, Wound.Blade);
                if (target is Hunter hunter)
                    if (knife.shove > 0) hunter.Stagger(Movement.Flat(eye.forward).normalized * knife.shove);
                    else hunter.Hold();
                hit = true;
            }
            wall = !hit && World.CastRay(eye.position, eye.forward * knife.reach, out var there) ? there : null;
            return hit;
        }

        void Strike()
        {
            var game = Game.I;
            var heavy = Odd.Used(WeaponKind.Knife) != null;
            struck = true;
            if (Reach(Blade, out var wall))
            {
                Sfx.Play("Chop");
                game.Player.Kick(heavy ? 1.1f : 0.5f);
                Drink(1);
            }
            else if (wall is { } hit)
            {
                Fx.I.Dust(hit.point, hit.normal, true);
                if (!heavy) return;
                Sfx.Play("Clank");
                game.Player.Kick(0.8f);
            }
        }

        void Damage(Target target, float amount, Vector3 direction, Wound wound)
        {
            target.Damage(amount, direction, wound);
            sinceHit = 0;
            if (!target.Alive) sinceKill = 0;
        }

        void Launch(Transform eye)
        {
            var game = Game.I;
            var tuning = Kit.I.weapons.launcher.Copy();
            tuning.directDamage *= game.Boosts.damage;
            tuning.splashDamage *= game.Boosts.damage;
            var assist = game.Boosts.assist;
            var homing = game.Upgrades.Has(WeaponKind.Launcher, 2);
            float cone = homing ? Upgrades.HomingCone : assist * RocketCone, turn = homing ? Upgrades.HomingTurn : assist * RocketTurn;
            var from = eye.TransformPoint(6, -5, 17);
            Sfx.Play("Launch");
            if (!game.Upgrades.Has(WeaponKind.Launcher, 1))
            {
                Rocket.Launch(from, eye.forward, tuning, cone, turn);
                return;
            }
            // Four at once in a tight square, sharing the damage and the shove.
            tuning.directDamage *= Upgrades.QuadDamage;
            tuning.splashDamage *= Upgrades.QuadDamage;
            tuning.knockback /= 4;
            foreach (var (x, y) in new[] { (-1, -1), (1, -1), (-1, 1), (1, 1) })
            {
                var off = eye.right * x + eye.up * y;
                Rocket.Launch(from + off * 2.5f, (eye.forward + off * 0.03f).normalized, tuning, cone, turn);
            }
        }

        void Shoot(Transform eye, GunTuning gun)
        {
            var game = Game.I;
            Sfx.Play(current switch { WeaponKind.Revolver => Nailing ? "Nail" : Trading ? "Homobonus" : "Revolver", WeaponKind.Rifle => "Automatic", _ => "Shotgun" });
            var brass = current == WeaponKind.Rifle || Trading;
            if (brass) Sfx.Play("Brass", 0.35f, 0.15f, 0.45f);
            if (brass) Fx.I.Casing("Casing", eye.TransformPoint(9 * Out, -7, 20), eye.right * Out * Random.Range(120, 200) + Vector3.up * Random.Range(60, 130) + game.Player.State.velocity);
            var damage = gun.damage * game.Boosts.damage;
            var pierce = current == WeaponKind.Rifle && game.Upgrades.Has(current, 2) ? Upgrades.Pierce : 1;
            var ricochet = current == WeaponKind.Revolver && game.Upgrades.Has(current, 2);
            // A blast lands on each target all at once.
            var landed = new Dictionary<Target, (float damage, Vector3 way)>();
            void Land(Target target, Vector3 way) => landed[target] = (landed.TryGetValue(target, out var was) ? was.damage + damage : damage, way);

            foreach (var aimed in Aim.Pellets(eye.rotation, gun.pellets, gun.spread * game.Boosts.spread, shots * 2.1f))
            {
                var way = Assist(eye.position, aimed, gun);
                var struck = Trace(eye.position, way, gun.range, pierce, out var end, out var wall);
                foreach (var target in struck) Land(target, way);
                if (wall is { } hit) Fx.I.Dust(hit.point, hit.normal, Metal(hit.point - way * 4, way));
                if (wall is { } in_ && Nailing) Fx.I.Nail(in_.point, way);
                if (gun.pellets == 1) Fx.I.Tracer(eye.TransformPoint(Muzzle), aimed, end);
                if (!ricochet || struck.Count == 0) continue;
                Target next = null;
                foreach (var target in Target.All)
                    if (target != struck[0] && target.Alive && Vector3.Distance(end, target.Middle) < Upgrades.RicochetRange && World.Clear(end, target.Middle)
                        && (!next || Vector3.Distance(end, target.Middle) < Vector3.Distance(end, next.Middle))) next = target;
                if (!next) continue;
                var on = (next.Middle - end).normalized;
                Land(next, on);
                Fx.I.Tracer(end, on, next.Middle);
            }
            foreach (var hit in landed) Damage(hit.Key, hit.Value.damage, hit.Value.way, Wound.Shot);
            if (landed.Count > 0) Sfx.Play("Hit");
        }

        void Light(Transform eye, GunTuning gun)
        {
            var game = Game.I;
            Sfx.Play("Flare");
            var catches = game.Upgrades.Has(WeaponKind.Shotgun, 1);
            // From the middle, or it lands beside what you're aiming at.
            Flare.Launch(eye.position + eye.forward * 20 + eye.up * -4, Assist(eye.position, eye.forward, gun), gun.damage * game.Boosts.damage, catches ? 6 : 4, catches);
        }

        void Cast(Transform eye, GunTuning gun)
        {
            var game = Game.I;
            Sfx.Play("Harpoon");
            Harpoon.Launch(eye.position + eye.forward * 20 + eye.up * -4, Assist(eye.position, eye.forward, gun), gun.damage * game.Boosts.damage);
        }

        /// Where the line comes out.
        public static Vector3 Reel => Game.I.Player.Eye.TransformPoint(Muzzle);

        /// The nearest target (by angle) a shot would only just miss, and the way there.
        static Vector3 Assist(Vector3 origin, Vector3 way, GunTuning gun)
        {
            var best = float.PositiveInfinity;
            var bent = way;
            foreach (var target in Target.All)
            {
                if (!target.Alive) continue;
                var off = Aim.Bend(origin, way, target.Middle, Game.I.Boosts.assist, gun.pellets == 1 ? BulletPull : PelletPull, gun.range, out var towards);
                if (off >= best || !World.Clear(origin, target.Middle)) continue;
                best = off;
                bent = towards;
            }
            return bent;
        }

        /// Follows a bullet through up to `pierce` targets, nearest first, until a wall stops it.
        static List<Target> Trace(Vector3 origin, Vector3 way, float range, int pierce, out Vector3 end, out Hit? wall, int doors = 0)
        {
            wall = World.CastRay(origin, way * range, out var hit) ? hit : null;
            var stop = wall != null ? hit.fraction * range : range;
            // On through a doorway, if that comes first.
            var share = 1f;
            var door = doors < 6 ? Portal.On(origin, way * stop, out share) : null;
            if (door) (stop, wall) = (stop * share, null);
            var along = new List<(float at, Target target)>();
            foreach (var target in Target.All)
            {
                if (!target.Alive) continue;
                var at = Aim.RayBox(origin, way, target.Middle, target.half);
                if (at >= 0 && at < stop) along.Add((at, target));
            }
            along.Sort((a, b) => a.at.CompareTo(b.at));
            if (along.Count >= pierce)
            {
                along.RemoveRange(pierce, along.Count - pierce);
                stop = along[^1].at;
                wall = null;
            }
            end = origin + way * stop;
            var all = along.ConvertAll(a => a.target);
            if (!door || all.Count >= pierce) return all;
            Vector3 from = door.Beyond(end) + door.to.transform.forward, on = door.Turn * way;
            all.AddRange(Trace(from, on, range - stop, pierce - all.Count, out var last, out wall, doors + 1));
            Fx.I.Tracer(from, on, last);
            return all;
        }

        /// Models are mostly sheet metal; the plain boxes mostly aren't.
        static bool Metal(Vector3 from, Vector3 way) => Physics.Raycast(from, way, out var hit, 20, World.Mask) && hit.collider.name == "Metal";
    }
}
