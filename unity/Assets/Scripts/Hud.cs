using UnityEngine;

namespace PumpDump
{
    /// What's drawn flat over the world: the heart monitor, the rack of
    /// rounds, what you're carrying, and the menus. The same layout as the drawings.
    public class Hud : MonoBehaviour
    {
        static readonly Color Lcd = new Color32(110, 235, 140, 255), LcdRed = new Color32(235, 70, 60, 255);
        static readonly Color Blood = new Color32(120, 14, 14, 255), Bone = new Color32(228, 214, 190, 255), Dark = new Color32(14, 9, 10, 230);
        const float HitTime = 0.12f, KillTime = 0.28f, IntroTime = 2.6f, FoundTime = 4;
        /// How many squeezes on the beat it takes to know about them, and how long without hitting anybody means you're lost.
        const int Learned = 3;
        const float Lost = 10;
        /// Seconds the monitor takes to draw across.
        const float SweepTime = 2.4f;

        /// What everybody's told once, one at a time, each until they've done it.
        static readonly (Act act, string what)[] Lessons =
        {
            (Act.Forward, "RUN"), (Act.Fire, "HIT THEM"), (Act.Dash, "DASH. NOTHING CAN HURT YOU WHILE IT LASTS"), (Act.Jump, "JUMP, AND ONCE MORE IN THE AIR"), (Act.Slide, "SLIDE. FROM THE AIR, SLAM"),
        };
        const float ReadTime = 1.2f;
        const string Saved = "Taught";
        static int? taught;
        static float shown;

        static int Taught
        {
            get => taught ??= Dev.Running ? 0 : PlayerPrefs.GetInt(Saved);
            set
            {
                taught = value;
                if (!Dev.Running) PlayerPrefs.SetInt(Saved, value);
            }
        }

        /// Every tick, while what's pressed in it is still known.
        public static void Learn(float dt)
        {
            if (Game.I.Ritual || Game.I.Unarmed || Taught >= Lessons.Length) return;
            shown += dt;
            var act = Lessons[Taught].act;
            if (shown < ReadTime || !(act == Act.Forward ? GameInput.Move() != Vector2.zero : GameInput.Pressed(act))) return;
            Taught++;
            shown = 0;
        }

        static void Teach()
        {
            if (Taught >= Lessons.Length) return;
            var (act, what) = Lessons[Taught];
            var keys = act == Act.Forward ? string.Join(" ", System.Array.ConvertAll(new[] { Act.Forward, Act.Left, Act.Back, Act.Right }, a => GameInput.Name(a))) : GameInput.Name(act);
            float middle = Mathf.Round(Paint.Width / 2), y = Paint.Height - 44;
            Paint.Text($"[{keys}]", middle, y, "Head", new Color(1, 0.72f, 0.3f), 0.5f, Dark);
            Paint.Text(what, middle, y + 20, "Body", Bone, 0.5f, Dark);
        }

        /// Somebody who has to be got through, and how much of them's left.
        static void Bar(string name, float share, float y)
        {
            var middle = Mathf.Round(Paint.Width / 2);
            Paint.Text(name, middle, y, "Body", Bone, 0.5f, Dark);
            Paint.Fill(middle - 131, y + 14, 262, 7, Dark);
            Paint.Fill(middle - 130, y + 15, Mathf.Round(260 * Mathf.Clamp01(share)), 5, Blood);
            Paint.Fill(middle - 130, y + 15, Mathf.Round(260 * Mathf.Clamp01(share)), 1, new Color(0.8f, 0.2f, 0.16f));
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint) return;
            Paint.Begin();
            var game = Game.I;
            if (!game.Playing)
            {
                Paint.Middle();
                game.Menu.Draw();
                return;
            }
            if (game.Unarmed)
            {
                if (game.Dark > 0) Paint.Fill(0, 0, Paint.Width, Paint.Height, new Color(0, 0, 0, game.Dark));
                if (game.Errand)
                {
                    game.Errand.Draw();
                    Said(game);
                }
                return;
            }
            if (game.Player.Rush > 0.02f) Paint.Cover("Streaks", game.Player.Rush * 0.7f);
            var low = game.Heart.blood < Kit.I.heart.warnBelow;
            if (game.Heart.Flatlined && !(game.Ritual && game.Ritual.Now == Ritual.Part.Dark)) Paint.Cover("Flatline", 0.75f + 0.25f * Mathf.Sin(Time.time * 5));
            if (game.Heart.hyper) Paint.Cover("Hurt", 0.45f * Mathf.Exp(-9 * game.Heart.sinceBeat));
            if (game.Health.flash > 0) Paint.Cover("Hurt", game.Health.flash);
            if (game.Ritual)
            {
                game.Ritual.Draw();
                if (game.Ritual.Now >= Ritual.Part.Heart) Monitor(game, low);
                if (game.Ritual.Now == Ritual.Part.Heart) Beat(game);
                Words(game, low && game.Ritual.Now == Ritual.Part.Heart);
                return;
            }
            if (game.Dying)
            {
                Monitor(game, low);
                LastChance(game);
                return;
            }
            Crosshair(game);
            Beat(game);
            Monitor(game, low);
            if (game.Weapons.current != WeaponKind.Knife) Rounds(game);
            Carrying(game);
            if (game.Dark > 0) Paint.Fill(0, 0, Paint.Width, Paint.Height, new Color(0, 0, 0, game.Dark));
            Words(game, low);
            Teach();
        }

        /// The crosshair you've chosen, if any.
        public static void Aim(float x, float y)
        {
            if (Settings.Crosshair.On) Paint.Cut("Crosshair", x, y, new RectInt(33 * ((int)Settings.Crosshair.Value - 1), 0, 33, 33));
        }

        static void Crosshair(Game game)
        {
            float x = Mathf.Round(Paint.Width / 2) - 16, y = Mathf.Round(Paint.Height / 2) - 16;
            Aim(x, y);
            if (!Settings.Marks.On) return;
            if (game.Weapons.sinceKill < KillTime) Paint.Cut("Crosshair", x, y, new RectInt(297, 0, 33, 33));
            else if (game.Weapons.sinceHit < HitTime) Paint.Cut("Crosshair", x, y, new RectInt(264, 0, 33, 33));
        }

        /// Two marks that close on the middle as the next beat comes: squeeze as they meet. Grey until it's had time to
        /// fill, and the redder, the nearer you're facing the way on.
        static void Beat(Game game)
        {
            var heart = game.Heart;
            if (!heart.held || heart.Flatlined) return;
            float x = Mathf.Round(Paint.Width / 2), y = Mathf.Round(Paint.Height / 2) + 18;
            var hit = heart.sincePerfect < 0.25f;
            var off = hit ? 3 : 3 + Mathf.Round(26 * Mathf.Clamp01(1 - heart.sinceBeat * heart.bpm / 60));
            var ink = hit ? Lcd : !heart.Ready(Kit.I.heart) ? new Color(0.45f, 0.42f, 0.4f, 0.8f) : Color.Lerp(Bone, new Color(1, 0.16f, 0.1f), Mathf.InverseLerp(0.5f, 1, heart.pull));
            foreach (var side in new[] { -1, 1 })
            {
                Paint.Fill(x + side * off - (side < 0 ? 2 : 0), y - 1, 4, 10, Dark);
                Paint.Fill(x + side * off - (side < 0 ? 1 : -1), y, 2, 8, ink);
            }
        }

        /// All there is to say while your heart's stopped for good, unless.
        static void LastChance(Game game)
        {
            float middle = Mathf.Round(Paint.Width / 2), y = Mathf.Round(Paint.Height / 2);
            var red = new Color(0.95f, 0.2f, 0.16f);
            Paint.Text(game.Heart.held ? $"[{GameInput.Name(Act.Fire)}] PUMP IT" : $"[{GameInput.Name(Act.Heart)}] RIP IT OUT", middle, y - 8, "Head", red, 0.5f, Dark);
            Paint.Fill(middle - 61, y + 18, 122, 6, Dark);
            Paint.Fill(middle - 60, y + 19, Mathf.Round(120 * game.DyingLeft), 4, red);
            // One for each squeeze it still wants.
            var all = Kit.I.heart.windPumps;
            for (var i = 0; i < all; i++) Paint.Fill(middle - all * 6 + i * 12 + 2, y + 30, 8, 8, i < all - game.PumpsLeft ? Lcd : Dark);
        }

        static void Monitor(Game game, bool low)
        {
            // Out of the way of the gun.
            float x = Settings.Side == Side.Left ? Paint.Width - 190 : 5, y = Paint.Height - 96, foot = y + 92;
            var heart = game.Heart;
            var health = Mathf.CeilToInt(Mathf.Max(game.Health.current, 0));
            Paint.Art("Monitor", x, y);
            // Out cold, wincing, fading, or looking about.
            var share = game.Health.current / game.Health.max;
            var face = heart.Flatlined ? 5 : game.Health.flash > 0.35f ? 3 : share < 0.35f || low ? 4 : (int)(game.Clock * 0.7f) % 5 is var glance and < 3 ? glance : 0;
            Paint.Cut("Faces", x + 11, foot - 56, new RectInt(face * 44, 0, 44, 44));

            var colour = heart.Flatlined || (low && Mathf.Repeat(Time.time, 0.5f) < 0.25f) ? LcdRed : Lcd;
            var beats = heart.Flatlined ? 0 : heart.bpm / 60f * SweepTime;
            Paint.Trace(x + 65, foot - 61, 71, 24, beats, 0, colour, Mathf.Repeat(game.Clock / SweepTime, 1));
            Paint.Text(game.Rate.name, x + 66, foot - 41, "Small", colour);
            Paint.Text(heart.Flatlined ? "0" : heart.bpm.ToString(), x + 135, foot - 41, "Small", colour, 1);
            Paint.Drums(health, 3, x + 66, foot - 24, share < 0.35f);
            for (var i = 0; i < Kit.I.movement.dashCharges; i++)
            {
                var charge = Mathf.Clamp01(game.Player.Stamina - i);
                float bx = x + 113 + 12 * i, by = foot - 16;
                if (charge >= 1)
                {
                    Paint.Glow(bx + 0.5f, by + 0.5f, 26, new Color(1, 0.55f, 0.15f, 0.8f));
                    Paint.Fill(bx - 1, by - 2, 3, 5, new Color(1, 0.84f, 0.47f));
                    Paint.Fill(bx - 2, by - 1, 5, 3, new Color(1, 0.84f, 0.47f));
                }
                else if (charge > 0) Paint.Glow(bx + 0.5f, by + 0.5f, 14, new Color(0.8f, 0.25f, 0.06f, charge * 0.5f));
            }
            var tall = Mathf.RoundToInt(47 * heart.blood);
            if (heart.sincePerfect < 0.3f) Paint.Glow(x + 172, foot - 17 - tall, 40 * (1 - heart.sincePerfect / 0.3f), new Color(1, 0.3f, 0.2f, 0.9f));
            if (tall > 0) Paint.Cut("VialBlood", x + 166, foot - 17 - tall, new RectInt(0, 0, 13, tall));
            Paint.Art("VialGlass", x + 166, foot - 65);
            if (heart.room < 1) // clamped shut above here
            {
                var lid = Mathf.RoundToInt(47 * heart.room);
                Paint.Fill(x + 167, foot - 64, 11, 47 - lid, new Color(0.02f, 0.02f, 0.02f, 0.75f));
                Paint.Fill(x + 162, foot - 19 - lid, 21, 4, new Color(0.62f, 0.64f, 0.62f));
                Paint.Fill(x + 162, foot - 16 - lid, 21, 1, new Color(0.2f, 0.21f, 0.2f));
            }
        }

        static void Rounds(Game game)
        {
            float x = Settings.Side == Side.Left ? 6 : Paint.Width - 172, y = Paint.Height - 42;
            var weapons = game.Weapons;
            var magazine = weapons.Rules(weapons.current).magazine;
            var loaded = Mathf.Min(weapons.Gun.loaded, magazine);
            Paint.Art("Rail", x, y);
            var (cell, step, most) = weapons.current switch { WeaponKind.Revolver when Odd.Used(weapons.current) == "Homobonus" => (3, 8, 13), WeaponKind.Revolver when Odd.Used(weapons.current) != null => (3, 11, 10), WeaponKind.Revolver => (1, 18, 6), WeaponKind.Shotgun when Odd.Used(weapons.current) != "Harpoon" => (2, 26, 4), WeaponKind.Rifle => (3, 11, 10), _ => (4, 26, 4) };
            // The rifle's magazine holds more than the rail: each round on it stands for a share.
            var shown = Mathf.Min(magazine, most);
            var full = Mathf.CeilToInt((float)loaded / magazine * shown);
            for (var i = 0; i < shown; i++) Paint.Cut("Rounds", x + 8 + i * step, y - 3, new RectInt(i < full ? cell * 16 : 0, 0, 16, 44));
            // Rockets are counted, all of them.
            var count = weapons.current == WeaponKind.Launcher && weapons.Rockets != Gun.Endless ? weapons.Rockets : loaded;
            Paint.Drums(count, 3, x + 124, y + 15, count == 0);
            Paint.Art("Plate", x + 50, y - 17);
            Paint.Text(Weapons.Name(weapons.current, game.Upgrades), x + 108, y - 12, "Body", new Color32(24, 10, 6, 255), 0.5f, new Color32(236, 170, 80, 255));
        }

        /// What you're carrying for the next gate, on a tag; or in training, how many times they've had to get back up.
        static void Carrying(Game game)
        {
            var x = Paint.Width - 92;
            var key = game.Shut is { Carried: true } gate ? gate.plan : null;
            if (key != null || game.LevelIndex == Levels.Training) Paint.Art("Toe", x, 0);
            if (key != null) Paint.Art("Key" + key.piece, x + 42 - 13, 31);
            else if (game.LevelIndex == Levels.Training) Paint.Text(game.Kills.ToString(), x + 42, 37, "Head", Blood, 0.5f);
            if (Settings.Clock.On) Paint.Text(Clock(game.Clock), x + 42, 64, "Body", Bone, 0.5f, Dark);
        }

        /// The last thing anybody shouted.
        static void Said(Game game)
        {
            if (Settings.Words.On && Hunter.said != null && game.Clock - Hunter.saidAt < FoundTime) Paint.Text($"\"{Hunter.said}\"", Mathf.Round(Paint.Width / 2), Paint.Height - 96, "Body", Bone, 0.5f, Dark);
        }

        /// The few times the game needs to say something.
        static void Words(Game game, bool low)
        {
            float middle = Mathf.Round(Paint.Width / 2);
            void Say(string text, float y, Color colour) => Paint.Text(text, middle, y, "Body", colour, 0.5f, Dark);

            if (game.Clock < IntroTime && !game.Ritual)
            {
                var fade = Mathf.Clamp01((IntroTime - game.Clock) * 1.5f);
                Paint.Text(game.Level.name, middle, 72, "Ink", new Color(0.72f, 0.06f, 0.06f, fade), 0.5f, new Color(0.03f, 0.01f, 0.01f, fade * 0.8f));
            }
            if (game.Clock - Found.when < FoundTime && game.Clock >= Found.when)
            {
                var gun = Found.latest;
                Say(Found.key is { } key ? key.Name : Found.crate ? $"ROCKETS  +{Weapons.CrateOfRockets}" : gun is { } kind ? $"{Weapons.Name(kind)}  [{GameInput.Name(Act.Weapon1 + (int)kind)}]" : $"A SPARE HEART  +{Found.Spare:0} HEALTH", Mathf.Round(Paint.Height / 2) + 44, new Color(1, 0.72f, 0.3f));
                if (Found.secret) Say($"SECRET {game.SecretsFound} OF {game.Level.Hidden}", Mathf.Round(Paint.Height / 2) + 30, new Color(0.95f, 0.2f, 0.16f));
                Say(Found.key?.piece switch { Piece.Hand => "THERE'S A GATE THAT'LL WANT TO SHAKE IT", Piece.Eye => "THERE'S A GATE THAT'LL WANT TO SEE IT", Piece.Keys => "THE TAG SAYS OCHRE. SO DOES ONE OF THE CARS", _ => null } ?? (Found.crate ? "FRAGILE, IT SAYS. SO IS EVERYBODY" : Found.Remark(gun)), Mathf.Round(Paint.Height / 2) + 58, Bone);
                if (gun is { } odd && Odd.Used(odd) != null) Say($"[{GameInput.Name(Act.Swap)}] TO SWAP WITH THE OLD ONE", Mathf.Round(Paint.Height / 2) + 72, Bone);
            }
            if (game.Clock - Penitent.Gave is >= 0 and < FoundTime)
            {
                var y = Mathf.Round(Paint.Height / 2);
                Paint.Art("Mask", middle - 54, y - 92);
                Paint.Fill(middle - 58, y + 49, 116, 46, Color.black); // the room's white
                Say($"SECRET {game.SecretsFound} OF {game.Level.Hidden}", y + 52, new Color(0.95f, 0.2f, 0.16f));
                Say("GOD'S MASK", y + 66, new Color(1, 0.72f, 0.3f));
                Say("IT'S STILL WARM", y + 80, Bone);
            }
            Said(game);
            if (game.ExitOpen && game.NextStop == null && !game.Ritual && game.Level.exit is { } exit)
            {
                var way = Way(exit - game.Player.State.position, game.Player.Yaw);
                Say(game.Level.leave, 20, Bone);
                Say(way, 34, new Color(1, 0.72f, 0.3f));
            }
            if (game.Errand && !game.Ritual) Home(game, Say);
            if (game.Prompt is { } prompt) Say(prompt, 20, new Color(1, 0.72f, 0.3f));
            if (game.Asking is { } shut && shut) Say(shut.Live ? shut.plan.hint : shut.plan.dead, 34, Bone);
            if ((game.Tower ? game.Tower.Now.Bar : game.Customer ? game.Customer.Bar : game.Errand ? game.Errand.Bar : null) is { } bar) Bar(bar.name, bar.share, game.Errand ? 50 : 40); // under what you're told to do
            if (game.Hearing && game.Clock - game.HeardAt < IntroTime) Say("YOU CAN HEAR THEIR HEARTS", game.Tower && game.Tower.Now.Bar != null ? 66 : 52, new Color(0.95f, 0.2f, 0.16f));
            if (game.Heart.sinceTended < FoundTime)
            {
                var well = game.Heart.room >= 1;
                Say(well ? "DISCHARGED. YOUR HEART FILLS ALL THE WAY AGAIN" : $"THE DOCTOR HAS SEEN YOU. YOUR HEART ONLY FILLS TO {game.Heart.room * 100:0}%", 72, well ? new Color(0.45f, 0.95f, 0.5f) : new Color(0.95f, 0.2f, 0.16f));
                if (!well) Say("KILL THE DOCTOR TO BE DISCHARGED", 86, Bone);
            }
            if (game.Heart.sinceHyper < FoundTime) Say(game.Heart.hyper ? $"{game.Heart.bpm} BPM. KEEP IT PUMPED OR IT'S OVER" : "THAT'S ALL IT HAD IN IT", Mathf.Round(Paint.Height / 2) + 58, new Color(1, 0.72f, 0.3f));
            else if (game.Heart.held && game.Heart.heldFor < FoundTime)
            {
                var y = Mathf.Round(Paint.Height / 2) + 58;
                void Next(string text)
                {
                    Say(text, y, Bone);
                    y += 14;
                }
                if (game.Both && !low) Next($"[{GameInput.Name(Act.Hang)}] SQUEEZE");
                if (game.Heart.perfects < Learned) Next("SQUEEZE ON THE BEAT. IT DOES TWICE AS MUCH");
                else if (!game.Ritual && game.Weapons.sinceHit > Lost) Next("LOST? IT BEATS HARDER WHEN YOU FACE THE WAY ON");
                if (!low && !game.Hyped && !game.Heart.hyper && !game.Ritual) Next($"[{GameInput.Name(Act.Hyper)}] HYPER. IT'LL ONLY TAKE IT ONCE");
            }
            if (game.Clock - game.Risen is >= 0 and < FoundTime) Say("NOT YET. NO MORE OF THOSE UNTIL THE NEXT CHECKPOINT", 86, Bone);
            if (game.Clock - game.Stopped is >= 0 and < IntroTime) Say("CHECKPOINT. DIE HERE AS OFTEN AS YOU LIKE", 104, Bone);
            if (game.Weapons.current == WeaponKind.Launcher && !game.Heart.held && game.Weapons.Rockets == 0) Say("OUT OF ROCKETS. LOOK FOR A CRATE", Mathf.Round(Paint.Height / 2) + 40, new Color(1, 0.72f, 0.3f));
            var blink = Mathf.Repeat(Time.time, 0.6f) < 0.4f;
            if (low && !game.Heart.held && !game.Ritual) Say($"[{GameInput.Name(Act.Quick)}] FOR A QUICK SQUEEZE", Mathf.Round(Paint.Height / 2) + 40, Bone);
            if (low && blink) Say(game.Both ? $"[{GameInput.Name(Act.Hang)}] SQUEEZE" : game.Heart.held ? "SQUEEZE" : $"[{GameInput.Name(Act.Heart)}] " + (game.Heart.Flatlined ? "YOUR HEART STOPPED" : "YOUR HEART'S FADING"), Mathf.Round(Paint.Height / 2) + 26, new Color(0.95f, 0.2f, 0.16f));
        }

        /// What you're after, when that changes or you ask your heart, and whatever you're reading.
        static void Home(Game game, System.Action<string, float, Color> say)
        {
            var amber = new Color(1, 0.72f, 0.3f);
            if (!game.Errand.Out && game.Prompt == null && (game.Clock - game.Errand.ToldAt < IntroTime + 2 || game.Heart.held))
            {
                var (what, how) = game.Errand.Aim;
                say(what, 20, Bone);
                say(how, 34, amber);
            }
            if (game.Errand.Reading is not { } clue) return;
            var lines = Paint.Wrap(clue.words, "Body", 400);
            float y = Paint.Height - 178, middle = Mathf.Round(Paint.Width / 2);
            Paint.Fill(middle - 214, y - 8, 428, 30 + 14 * lines.Count, new Color(0.04f, 0.02f, 0.03f, 0.72f));
            say(clue.title, y, amber);
            for (var i = 0; i < lines.Count; i++) say(lines[i], y + 18 + 14 * i, Bone);
        }

        /// Which way something is, and how far: "LEFT 42 M, UP".
        public static string Way(Vector3 to, float yaw)
        {
            var flat = Movement.Flat(to);
            var off = Mathf.DeltaAngle(yaw * Mathf.Rad2Deg, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg) * Mathf.Deg2Rad;
            var word = Mathf.Abs(off) < 0.4f ? "AHEAD" : Mathf.Abs(off) > 2.6f ? "BEHIND" : off > 0 ? "RIGHT" : "LEFT";
            return $"{word} {flat.magnitude * 0.0254f:0} M" + (to.y > 150 ? ", UP" : to.y < -150 ? ", DOWN" : "");
        }

        public static string Clock(float seconds) => $"{(int)seconds / 60}:{(int)seconds % 60:00}";
    }
}
