using UnityEngine;

namespace PumpDump
{
    /// What's drawn flat over the world: the weapon or heart in your hands, the heart monitor, the
    /// rack of rounds, how many hunters are left, and the menus. The same layout as the drawings.
    public class Hud : MonoBehaviour
    {
        static readonly Color Lcd = new Color32(110, 235, 140, 255), LcdRed = new Color32(235, 70, 60, 255);
        static readonly Color Blood = new Color32(120, 14, 14, 255), Bone = new Color32(228, 214, 190, 255), Dark = new Color32(14, 9, 10, 230);
        const float HitTime = 0.12f, KillTime = 0.28f, SqueezeTime = 0.3f, IntroTime = 2.6f;
        /// Seconds the monitor takes to draw across.
        const float SweepTime = 2.4f;

        float stride, swayed;
        Vector2 look;
        float lastYaw;

        void Update()
        {
            var game = Game.I;
            if (!game.Playing) return;
            var state = game.Player.State;
            var speed = state.onGround && !state.sliding ? Movement.Flat(state.velocity).magnitude : 0;
            stride += Time.deltaTime * speed / 62;
            swayed = Mathf.MoveTowards(swayed, Mathf.Clamp01(speed / 300), Time.deltaTime * 6);
            // What you hold drags behind when you turn.
            var turn = Mathf.DeltaAngle(lastYaw * Mathf.Rad2Deg, game.Player.Yaw * Mathf.Rad2Deg);
            lastYaw = game.Player.Yaw;
            look.x = Mathf.Lerp(look.x, Mathf.Clamp(turn * 2.5f, -7, 7), 1 - Mathf.Exp(-14 * Time.deltaTime));
            look.y = Mathf.Lerp(look.y, state.onGround ? 0 : Mathf.Clamp(state.velocity.y / 90, -2, 7), 1 - Mathf.Exp(-9 * Time.deltaTime));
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
            if (game.Player.Rush > 0.02f) Paint.Cover("Streaks", game.Player.Rush * 0.7f);
            if (!game.Player.SeesSelf) Hands(game);
            var low = game.Heart.blood < Kit.I.heart.warnBelow;
            if (game.Heart.Flatlined) Paint.Cover("Flatline", 0.75f + 0.25f * Mathf.Sin(Time.time * 5));
            if (game.Health.flash > 0) Paint.Cover("Hurt", game.Health.flash);
            Crosshair(game);
            Monitor(game, low);
            if (game.Weapons.current != WeaponKind.Machete) Rounds(game);
            Left(game);
            Words(game, low);
        }

        /// The sheets are cut off at the right and bottom, so they only ever sway down and to the right.
        void Hands(Game game)
        {
            var weapons = game.Weapons;
            var centred = Settings.CentredWeapon;
            var bob = new Vector2((1 + Mathf.Sin(stride * Mathf.PI)) * 4, Mathf.Abs(Mathf.Cos(stride * Mathf.PI)) * 5) * swayed;
            var at = new Vector2(Mathf.Max(0, bob.x + Mathf.Max(look.x, 0) + 2), Mathf.Max(0, bob.y + look.y));
            // Up from below when it's brought out.
            var up = 1 - Mathf.Clamp01(weapons.drawnFor / Weapons.SwitchTime);
            at.y += up * up * 150;
            at = new Vector2(Mathf.Round(at.x), Mathf.Round(at.y));

            void Put(string name, string anim, float t, bool middle)
            {
                var sheet = Kit.I.Sheet(middle && name != "Heart" ? name + "_mid" : centred && name == "Heart" ? "Heart_mid" : name);
                var shift = middle ? (Paint.Width - 640) / 2 : Paint.Width - 640;
                Paint.Frame(sheet, anim, t, Mathf.Round(sheet.info.x + shift + at.x), Mathf.Round(sheet.info.y + Paint.Height - 360 + at.y));
            }

            var heart = game.Heart;
            if (heart.held)
            {
                var state = heart.blood < Kit.I.heart.warnBelow ? "low" : "full";
                if (heart.sinceSqueeze < SqueezeTime) Put("Heart", "squeeze_" + state, heart.sinceSqueeze / SqueezeTime, true);
                else if (heart.Flatlined) Put("Heart", "dead", Mathf.Repeat(Time.time * 0.7f, 1), true);
                else Put("Heart", "beat_" + state, heart.sinceBeat * heart.bpm / 60, true);
                return;
            }
            // A slash takes over from whatever's out.
            if (weapons.sinceSwing < Weapons.SwingTime)
            {
                Put(Weapons.Sheet(WeaponKind.Machete, game.Upgrades), "swing", weapons.sinceSwing / Weapons.SwingTime, centred);
                return;
            }
            var name = Weapons.Sheet(weapons.current, game.Upgrades);
            var (_, interval, reload) = weapons.Rules(weapons.current);
            var fire = weapons.current switch { WeaponKind.LewisGun => 0.075f, WeaponKind.Revolver => 0.26f, WeaponKind.Shotgun => 0.36f, _ => 0.42f };
            if (weapons.Gun.Reloading && weapons.current != WeaponKind.Machete) Put(name, "reload", weapons.Gun.reloading / reload, centred);
            else if (weapons.current != WeaponKind.Machete && weapons.sinceShot < fire && weapons.drawnFor > weapons.sinceShot) Put(name, "fire", weapons.sinceShot / fire, centred);
            else Put(name, "idle", 0, centred);
        }

        static void Crosshair(Game game)
        {
            float x = Mathf.Round(Paint.Width / 2) - 16, y = Mathf.Round(Paint.Height / 2) - 16;
            Paint.Cut("Crosshair", x, y, new RectInt(0, 0, 33, 33));
            if (game.Weapons.sinceKill < KillTime) Paint.Cut("Crosshair", x, y, new RectInt(66, 0, 33, 33));
            else if (game.Weapons.sinceHit < HitTime) Paint.Cut("Crosshair", x, y, new RectInt(33, 0, 33, 33));
        }

        static void Monitor(Game game, bool low)
        {
            float x = 5, y = Paint.Height - 96, foot = y + 92;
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
            Paint.Text(game.Tier.name, x + 66, foot - 41, "Small", colour);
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
        }

        static void Rounds(Game game)
        {
            float x = Paint.Width - 172, y = Paint.Height - 42;
            var weapons = game.Weapons;
            var magazine = weapons.Rules(weapons.current).magazine;
            var loaded = Mathf.Min(weapons.Gun.loaded, magazine);
            Paint.Art("Rail", x, y);
            var (cell, step, most) = weapons.current switch { WeaponKind.Revolver => (1, 18, 6), WeaponKind.Shotgun => (2, 26, 4), WeaponKind.LewisGun => (3, 11, 10), _ => (4, 26, 4) };
            // The Lewis gun's pan holds more than the rail: each round on it stands for a share.
            var shown = Mathf.Min(magazine, most);
            var full = Mathf.CeilToInt((float)loaded / magazine * shown);
            for (var i = 0; i < shown; i++) Paint.Cut("Rounds", x + 8 + i * step, y - 3, new RectInt(i < full ? cell * 16 : 0, 0, 16, 44));
            Paint.Drums(loaded, 3, x + 124, y + 15, loaded == 0);
            Paint.Art("Plate", x + 50, y - 17);
            Paint.Text(Weapons.Name(weapons.current), x + 108, y - 12, "Body", new Color32(24, 10, 6, 255), 0.5f, new Color32(236, 170, 80, 255));
        }

        static void Left(Game game)
        {
            var x = Paint.Width - 92;
            Paint.Art("Toe", x, 0);
            // They get back up in training, so count the kills.
            Paint.Text((game.LevelIndex == Levels.Training ? game.Kills : game.Left).ToString(), x + 42, 37, "Head", Blood, 0.5f);
        }

        /// The few times the game needs to say something.
        static void Words(Game game, bool low)
        {
            float middle = Mathf.Round(Paint.Width / 2);
            void Say(string text, float y, Color colour) => Paint.Text(text, middle, y, "Body", colour, 0.5f, Dark);

            if (game.Clock < IntroTime)
            {
                var fade = Mathf.Clamp01((IntroTime - game.Clock) * 1.5f);
                Paint.Text(game.Level.name, middle, 72, "Ink", new Color(0.72f, 0.06f, 0.06f, fade), 0.5f, new Color(0.03f, 0.01f, 0.01f, fade * 0.8f));
            }
            if (game.ExitOpen && game.Level.exit is { } exit)
            {
                var way = Way(exit - game.Player.State.position, game.Player.Yaw);
                Say("THEY'RE ALL DEAD. GET OUT", 20, Bone);
                Say(way, 34, new Color(1, 0.72f, 0.3f));
            }
            var blink = Mathf.Repeat(Time.time, 0.6f) < 0.4f;
            if (low && blink) Say(game.Heart.held ? "SQUEEZE" : game.Heart.Flatlined ? "[Q] YOUR HEART STOPPED" : "[Q] YOUR HEART'S FADING", Mathf.Round(Paint.Height / 2) + 26, new Color(0.95f, 0.2f, 0.16f));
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
