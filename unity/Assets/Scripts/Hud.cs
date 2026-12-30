using UnityEngine;

namespace PumpDump
{
    /// What's drawn flat over the world: the heart monitor, the rack of
    /// rounds, how many hunters are left, and the menus. The same layout as the drawings.
    public class Hud : MonoBehaviour
    {
        static readonly Color Lcd = new Color32(110, 235, 140, 255), LcdRed = new Color32(235, 70, 60, 255);
        static readonly Color Blood = new Color32(120, 14, 14, 255), Bone = new Color32(228, 214, 190, 255), Dark = new Color32(14, 9, 10, 230);
        const float HitTime = 0.12f, KillTime = 0.28f, IntroTime = 2.6f, FoundTime = 4;
        /// Seconds the monitor takes to draw across.
        const float SweepTime = 2.4f;

        /// What he says, white on a black strip: behind it there's him, and white wall.
        static void Ask(string question, float heard)
        {
            var lines = Paint.Wrap(question, "Ink", (int)Paint.Width - 80);
            const int tall = 34;
            var (middle, top) = (Mathf.Round(Paint.Width / 2), Paint.Height - 36 - lines.Count * tall);
            foreach (var line in lines)
            {
                var wide = Paint.Measure(line, "Ink") + 20;
                Paint.Fill(middle - Mathf.Round(wide / 2), top, wide, tall, new Color(0.02f, 0.02f, 0.025f, heard));
                Paint.Text(line, middle, top + 4, "Ink", new Color(0.96f, 0.96f, 0.96f, heard), 0.5f);
                top += tall;
            }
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
            if (game.Unarmed) // in the white house there's nothing between you and it
            {
                if (game.Dark > 0) Paint.Fill(0, 0, Paint.Width, Paint.Height, new Color(0, 0, 0, game.Dark));
                if (game.House && game.House.Asking != null) Ask(game.House.Asking, game.House.Heard);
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
                Words(game, low && game.Ritual.Now == Ritual.Part.Heart);
                return;
            }
            Crosshair(game);
            Monitor(game, low);
            if (game.Weapons.current != WeaponKind.Knife) Rounds(game);
            Left(game);
            if (game.Dark > 0) Paint.Fill(0, 0, Paint.Width, Paint.Height, new Color(0, 0, 0, game.Dark));
            Words(game, low);
        }

        static void Crosshair(Game game)
        {
            float x = Mathf.Round(Paint.Width / 2) - 16, y = Mathf.Round(Paint.Height / 2) - 16;
            if (Settings.Crosshair.On) Paint.Cut("Crosshair", x, y, new RectInt(0, 0, 33, 33));
            if (!Settings.Marks.On) return;
            if (game.Weapons.sinceKill < KillTime) Paint.Cut("Crosshair", x, y, new RectInt(66, 0, 33, 33));
            else if (game.Weapons.sinceHit < HitTime) Paint.Cut("Crosshair", x, y, new RectInt(33, 0, 33, 33));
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

        static void Left(Game game)
        {
            var x = Paint.Width - 92;
            Paint.Art("Toe", x, 0);
            // They get back up in training, and needn't die in the suburbs, so count the kills.
            Paint.Text((game.LevelIndex == Levels.Training || game.Level.flee ? game.Kills : game.Left).ToString(), x + 42, 37, "Head", Blood, 0.5f);
            if (Settings.Clock.On) Paint.Text(Clock(game.Clock), x + 42, 64, "Body", Bone, 0.5f, Dark);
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
                Say(Found.crate ? $"ROCKETS  +{Weapons.CrateOfRockets}" : gun is { } kind ? $"{Weapons.Name(kind)}  [{(int)kind + 1}]" : $"A SPARE HEART  +{Found.Spare:0} HEALTH", Mathf.Round(Paint.Height / 2) + 44, new Color(1, 0.72f, 0.3f));
                if (Found.secret) Say($"SECRET {game.SecretsFound} OF {game.Level.Hidden}", Mathf.Round(Paint.Height / 2) + 30, new Color(0.95f, 0.2f, 0.16f));
                Say(Found.crate ? "FRAGILE, IT SAYS. SO IS EVERYBODY" : Found.Remark(gun), Mathf.Round(Paint.Height / 2) + 58, Bone);
                if (gun is { } odd && Odd.Used(odd) != null) Say("[X] TO SWAP WITH THE OLD ONE", Mathf.Round(Paint.Height / 2) + 72, Bone);
            }
            if (Settings.Words.On && Hunter.said != null && game.Clock - Hunter.saidAt < FoundTime) Say($"\"{Hunter.said}\"", Paint.Height - 96, Bone);
            if (game.ExitOpen && !game.Ritual && game.Level.exit is { } exit)
            {
                var way = Way(exit - game.Player.State.position, game.Player.Yaw);
                Say(game.Left > 0 ? "GET OUT ALIVE" : game.Level.leave, 20, Bone);
                Say(way, 34, new Color(1, 0.72f, 0.3f));
            }
            if (game.Prompt is { } prompt) Say(prompt, 20, new Color(1, 0.72f, 0.3f));
            if (game.Tower && game.Tower.Now.Bar is { } bar)
            {
                Say(bar.name, 40, Bone);
                Paint.Fill(middle - 131, 54, 262, 7, Dark);
                Paint.Fill(middle - 130, 55, Mathf.Round(260 * Mathf.Clamp01(bar.share)), 5, Blood);
                Paint.Fill(middle - 130, 55, Mathf.Round(260 * Mathf.Clamp01(bar.share)), 1, new Color(0.8f, 0.2f, 0.16f));
            }
            if (game.Hearing && game.Clock - game.HeardAt < IntroTime) Say("YOU CAN HEAR THEIR HEARTS", game.Tower && game.Tower.Now.Bar != null ? 66 : 52, new Color(0.95f, 0.2f, 0.16f));
            if (game.Heart.sinceTended < FoundTime)
            {
                var well = game.Heart.room >= 1;
                Say(well ? "DISCHARGED. YOUR HEART FILLS ALL THE WAY AGAIN" : $"THE DOCTOR HAS SEEN YOU. YOUR HEART ONLY FILLS TO {game.Heart.room * 100:0}%", 72, well ? new Color(0.45f, 0.95f, 0.5f) : new Color(0.95f, 0.2f, 0.16f));
                if (!well) Say("KILL THE DOCTOR TO BE DISCHARGED", 86, Bone);
            }
            if (game.Heart.sinceHyper < FoundTime) Say(game.Heart.hyper ? $"{game.Heart.bpm} BPM. KEEP IT PUMPED OR IT'S OVER" : "THAT'S ALL IT HAD IN IT", Mathf.Round(Paint.Height / 2) + 58, new Color(1, 0.72f, 0.3f));
            else if (game.Heart.held && !game.Hyped && !game.Heart.hyper && game.Heart.heldFor < FoundTime) Say("[H] HYPER. IT'LL ONLY TAKE IT ONCE", Mathf.Round(Paint.Height / 2) + 58, Bone);
            if (game.Clock - game.Stopped is >= 0 and < IntroTime) Say("CHECKPOINT. DIE HERE AS OFTEN AS YOU LIKE", 104, Bone);
            if (game.Weapons.current == WeaponKind.Launcher && !game.Heart.held && game.Weapons.Rockets == 0) Say("OUT OF ROCKETS. LOOK FOR A CRATE", Mathf.Round(Paint.Height / 2) + 40, new Color(1, 0.72f, 0.3f));
            var blink = Mathf.Repeat(Time.time, 0.6f) < 0.4f;
            if (game.Both && !low && game.Heart.heldFor < FoundTime) Say("[RIGHT MOUSE] SQUEEZE", Mathf.Round(Paint.Height / 2) + 72, Bone);
            if (low && blink) Say(game.Both ? "[RIGHT MOUSE] SQUEEZE" : game.Heart.held ? "SQUEEZE" : game.Heart.Flatlined ? "[Q] YOUR HEART STOPPED" : "[Q] YOUR HEART'S FADING", Mathf.Round(Paint.Height / 2) + 26, new Color(0.95f, 0.2f, 0.16f));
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
