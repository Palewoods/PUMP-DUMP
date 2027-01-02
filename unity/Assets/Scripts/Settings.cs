using System;
using UnityEngine;

namespace PumpDump
{
    /// Where weapons are held.
    public enum Side { Right, Centre, Left }

    /// Something the player can change, kept between sessions: an amount to slide, or one of a few choices.
    public class Setting
    {
        public readonly string key, name;
        readonly float usual, least, most, step;
        readonly Func<float, string> says;
        float? now;

        public Setting(string key, string name, float usual, float least, float most, float step, Func<float, string> says = null)
        {
            (this.key, this.name, this.usual, this.least, this.most, this.step) = (key, name, usual, least, most, step);
            this.says = says ?? (v => $"{v * 100:0}%");
        }

        public Setting(string key, string name, int usual, params string[] choices) : this(key, name, usual, 0, choices.Length - 1, 1, v => choices[(int)v]) => Slides = false;

        public bool Slides { get; } = true;

        /// A scripted run (see Dev) neither uses the player's settings nor changes them.
        public float Value
        {
            get => now ??= Tidy(Dev.Running ? usual : PlayerPrefs.GetFloat(key, usual));
            set
            {
                now = Tidy(value);
                if (!Dev.Running) PlayerPrefs.SetFloat(key, now.Value);
            }
        }

        /// For choices of OFF and ON.
        public bool On => Value > 0;
        public string Says => says(Value);
        /// How far along the slider, 0 to 1.
        public float Along { get => Mathf.InverseLerp(least, most, Value); set => Value = Mathf.Lerp(least, most, value); }

        float Tidy(float v) => Mathf.Clamp(least + Mathf.Round((v - least) / step) * step, least, most);

        /// One step up or down. Choices go round and round.
        public void Turn(int by)
        {
            var to = Value + by * step;
            Value = Slides ? to : Mathf.Repeat(to, most + 1);
        }

        public void Reset() => Value = usual;
    }

    public static class Settings
    {
        public static readonly Setting
            Volume = new("volume", "MASTER VOLUME", 0.8f, 0, 1, 0.05f), Music = new("music", "MUSIC", 0.8f, 0, 1, 0.05f),
            Effects = new("effects", "GUNS AND GORE", 1f, 0, 1, 0.05f), Voices = new("voices", "VOICES", 1f, 0, 1, 0.05f),
            Heartbeat = new("heartbeat", "HEARTBEAT", 1f, 0, 1, 0.05f), Air = new("air", "WIND AND ROOMS", 1f, 0, 1, 0.05f),
            Away = new("away", "IN THE BACKGROUND", 0, "QUIET", "PLAY ON");
        /// Across a 16 by 9 screen.
        public static readonly Setting
            Sight = new("sight", "FIELD OF VIEW", 90, 75, 120, 5, v => $"{v:0}"), Window = new("window", "DISPLAY", 0, "FULL SCREEN", "WINDOW"),
            Pixels = new("pixels", "PIXELS", 1, "CHUNKY", "NORMAL", "FINE", "NONE"), Brightness = new("brightness", "BRIGHTNESS", 1, 0.5f, 1.5f, 0.05f),
            Sync = new("sync", "V-SYNC", 1, "OFF", "ON"), Limit = new("limit", "FRAME LIMIT", 0, "NONE", "60", "120", "144", "240"),
            Stretch = new("stretch", "SPEED STRETCH", 1f, 0, 1, 0.1f);
        public static readonly Setting
            Mouse = new("sensitivity", "MOUSE SPEED", 1, 0.2f, 3, 0.05f), Stick = new("stick", "STICK SPEED", 1, 0.2f, 3, 0.05f),
            Flip = new("flip", "UP AND DOWN", 0, "NORMAL", "FLIPPED"), Crosshair = new("crosshair", "CROSSHAIR", 1, "OFF", "THREE POSTS", "DOT", "PLUS", "RING", "BRACKETS", "CHEVRON", "HEART", "CORNERS"), Marks = new("marks", "HIT MARKS", 1, "OFF", "ON");
        public static readonly Setting
            Held = new("side", "WEAPON POSITION", 0, "RIGHT", "CENTRE", "LEFT"), Sway = new("sway", "WEAPON SWAY", 1f, 0, 1.5f, 0.1f), Shake = new("shake", "VIEW SHAKE", 1f, 0, 1.5f, 0.1f),
            Blood = new("blood", "BLOOD", 2, "NONE", "SOME", "ALL OF IT"), Words = new("words", "SUBTITLES", 1, "OFF", "ON"), Clock = new("clock", "CLOCK", 0, "OFF", "ON");

        public static readonly (string name, Setting[] all)[] Pages =
        {
            ("SOUND", new[] { Volume, Music, Effects, Voices, Heartbeat, Air, Away }),
            ("PICTURE", new[] { Sight, Window, Pixels, Brightness, Sync, Limit, Stretch }),
            ("AIMING", new[] { Mouse, Stick, Flip, Crosshair, Marks }),
            ("GAME", new[] { Held, Sway, Shake, Blood, Words, Clock }),
        };

        public static Side Side => (Side)(int)Held.Value;
        /// Up and down, in degrees, as the camera wants it.
        public static float Lens => 2 * Mathf.Rad2Deg * Mathf.Atan(Mathf.Tan(Sight.Value * Mathf.Deg2Rad / 2) * 9 / 16);
        /// How many lines the world is drawn in before it's blown up to fit.
        public static int Lines => (int)Pixels.Value switch { 0 => 240, 1 => Game.Lines, 2 => 540, _ => 10000 };

        public static float Loudness(string sound) => (sound switch { "Pain" or "Death" or "Hurt" => Voices, "Heartbeat" => Heartbeat, _ => Effects }).Value;

        static bool windowed;

        /// Whatever the engine has to be told. Every frame, so nothing has to say when it changes.
        public static void Apply()
        {
            AudioListener.volume = Application.isFocused || Away.On || Dev.Running ? Volume.Value : 0;
            QualitySettings.meshLodThreshold = Lines > 540 ? 1.5f : 3; // how soon far-off models thin out: big pixels hide it
            QualitySettings.vSyncCount = Sync.On ? 1 : 0;
            Application.targetFrameRate = (int)Limit.Value switch { 1 => 60, 2 => 120, 3 => 144, 4 => 240, _ => -1 };
            if (Dev.Running || Window.On == windowed) return;
            windowed = Window.On;
            var size = Screen.currentResolution;
            if (windowed) Screen.SetResolution(1280, 720, FullScreenMode.Windowed);
            else Screen.SetResolution(size.width, size.height, FullScreenMode.FullScreenWindow);
        }

        /// The game starts however it was left.
        public static void Begin() => windowed = !Screen.fullScreen;
    }
}
