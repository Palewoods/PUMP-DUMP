using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

namespace PumpDump
{
    public enum Act { Jump, Dash, Slide, Fire, Heart, Melee, Weapon1, Weapon2, Weapon3, Weapon4, Weapon5, Next, Previous, Reload, View, Restart, Hang, Swap, Hyper, Quick, Forward, Back, Left, Right, Count }

    /// Named actions, so gameplay never asks about keys. Presses are remembered until a fixed tick
    /// has seen them, however many frames or ticks pass.
    public static class GameInput
    {
        static readonly bool[] pressed = new bool[(int)Act.Count];
        /// Held down by a script (see Dev), as if by the player.
        public static readonly bool[] Script = new bool[(int)Act.Count];
        public static Vector2 ScriptMove;

        /// Went down since the last tick.
        public static bool Pressed(Act act) => pressed[(int)act];

        /// Every frame while playing.
        public static void Gather()
        {
            for (var act = Act.Jump; act < Act.Count; act++) pressed[(int)act] |= Read(act, true);
        }

        /// After every tick, and when play starts.
        public static void Clear() => System.Array.Clear(pressed, 0, pressed.Length);

        public static bool Held(Act act) => Read(act, false) || Script[(int)act];

        public static void Press(Act act) => pressed[(int)act] = true;

        static bool Read(Act act, bool down)
        {
            if (Dev.Running) return false; // or whoever's at the computer joins in
            foreach (var key in Keys[(int)act]) if (Down(key, down)) return true;
            if (Gamepad.current is not { } g) return false;
            bool On(ButtonControl b) => down ? b.wasPressedThisFrame : b.isPressed;
            return act switch
            {
                Act.Jump => On(g.buttonSouth), Act.Dash => On(g.rightShoulder), Act.Slide => On(g.buttonEast), Act.Fire => On(g.rightTrigger),
                Act.Heart => On(g.dpad.down), Act.Quick => On(g.leftShoulder), Act.Melee => On(g.rightStickButton), Act.Next => On(g.buttonNorth),
                Act.Reload => On(g.buttonWest), Act.View => On(g.dpad.up), Act.Restart => On(g.selectButton), Act.Swap => On(g.dpad.right),
                Act.Hyper => On(g.dpad.left), Act.Hang => On(g.leftTrigger),
                _ => false,
            };
        }

        public static Vector2 Move()
        {
            float Way(Act to, Act fro) => (Read(to, false) ? 1 : 0) - (Read(fro, false) ? 1 : 0);
            var v = ScriptMove + new Vector2(Way(Act.Right, Act.Left), Way(Act.Forward, Act.Back));
            if (!Dev.Running && Gamepad.current is { } g) v += g.leftStick.ReadValue();
            return Vector2.ClampMagnitude(v, 1);
        }

        /// This frame's turn, radians: x right, y up.
        public static Vector2 Look(float dt)
        {
            var turn = Vector2.zero;
            if (Dev.Running) return turn;
            if (Mouse.current is { } m) turn = m.delta.ReadValue() * (0.0022f * Settings.Mouse.Value);
            if (Gamepad.current is { } g)
            {
                var stick = g.rightStick.ReadValue();
                stick *= stick.magnitude; // small tilts aim finely
                turn += new Vector2(stick.x * 3.2f, stick.y * 2.2f) * (dt * Settings.Stick.Value);
            }
            if (Settings.Flip.On) turn.y = -turn.y;
            return turn;
        }

        // ---- which keys ----

        /// Anything you can press, as one number: a key as Unity counts them, or one of these on the mouse.
        const int LeftMouse = 1000, RightMouse = 1001, WheelUp = 1010, WheelDown = 1011;
        static readonly (int key, string name)[] OnMouse = { (LeftMouse, "LEFT MOUSE"), (RightMouse, "RIGHT MOUSE"), (1002, "MIDDLE MOUSE"), (1003, "MOUSE BACK"), (1004, "MOUSE FORWARD"), (WheelUp, "WHEEL UP"), (WheelDown, "WHEEL DOWN") };

        /// Everything that has a key, in the order they're listed, what they're called there, and their usual ones.
        public static readonly (Act act, string what, int[] usual)[] Acts =
        {
            (Act.Forward, "RUN FORWARD", new[] { (int)Key.W }), (Act.Back, "RUN BACK", new[] { (int)Key.S }), (Act.Left, "RUN LEFT", new[] { (int)Key.A }), (Act.Right, "RUN RIGHT", new[] { (int)Key.D }),
            (Act.Jump, "JUMP", new[] { (int)Key.Space }), (Act.Dash, "DASH", new[] { (int)Key.LeftShift }), (Act.Slide, "SLIDE, SLAM", new[] { (int)Key.LeftCtrl, (int)Key.C }), (Act.Hang, "HANG ON A WALL", new[] { RightMouse }),
            (Act.Fire, "SHOOT, SQUEEZE", new[] { LeftMouse }), (Act.Melee, "KNIFE", new[] { (int)Key.F }), (Act.Reload, "RELOAD", new[] { (int)Key.R }), (Act.Swap, "ODD WEAPON", new[] { (int)Key.X }),
            (Act.Heart, "HEART OUT, AWAY", new[] { (int)Key.Q }), (Act.Quick, "QUICK SQUEEZE", new[] { (int)Key.E }), (Act.Hyper, "HYPER", new[] { (int)Key.H }),
            (Act.Weapon1, "WEAPON 1", new[] { (int)Key.Digit1 }), (Act.Weapon2, "WEAPON 2", new[] { (int)Key.Digit2 }), (Act.Weapon3, "WEAPON 3", new[] { (int)Key.Digit3 }), (Act.Weapon4, "WEAPON 4", new[] { (int)Key.Digit4 }), (Act.Weapon5, "WEAPON 5", new[] { (int)Key.Digit5 }),
            (Act.Next, "NEXT WEAPON", new[] { WheelDown }), (Act.Previous, "WEAPON BEFORE", new[] { WheelUp }), (Act.View, "SEE YOURSELF", new[] { (int)Key.V }), (Act.Restart, "BACK TO START", new[] { (int)Key.Backspace }),
        };

        const string Saved = "keys";
        static int[][] keys;
        static int[][] Keys => keys ??= Load(Dev.Running ? "" : PlayerPrefs.GetString(Saved));

        static bool Real(int key) => System.Array.Exists(OnMouse, m => m.key == key) || (key > 0 && key < LeftMouse && System.Enum.IsDefined(typeof(Key), key) && key <= (int)Key.OEM5);

        /// "Jump:1;Slide:55,17", by name, so that a new one doesn't shift the rest. Whatever isn't in it has its usual.
        static int[][] Load(string text)
        {
            var all = new int[(int)Act.Count][];
            foreach (var (act, _, usual) in Acts) all[(int)act] = usual;
            foreach (var part in text.Split(';'))
            {
                var at = part.IndexOf(':');
                if (at < 0 || !System.Enum.TryParse(part[..at], out Act act) || act >= Act.Count || all[(int)act] == null) continue;
                var mine = new List<int>();
                foreach (var word in part[(at + 1)..].Split(',')) if (int.TryParse(word, out var key) && Real(key)) mine.Add(key);
                all[(int)act] = mine.ToArray();
            }
            return all;
        }

        static void Save()
        {
            if (Dev.Running) return;
            PlayerPrefs.SetString(Saved, string.Join(";", System.Array.ConvertAll(Acts, a => $"{a.act}:{string.Join(",", Keys[(int)a.act])}")));
            PlayerPrefs.Save();
        }

        /// This key and no other, and nothing else has it any more.
        public static void Bind(Act act, int key)
        {
            foreach (var (other, _, _) in Acts) Keys[(int)other] = System.Array.FindAll(Keys[(int)other], k => k != key);
            Keys[(int)act] = new[] { key };
            Save();
        }

        public static void Unbind()
        {
            keys = Load("");
            Save();
        }

        /// As it was written down, for the next session or a test.
        public static void Reread() => keys = null;

        public static int[] Of(Act act) => Keys[(int)act];

        /// What to press, for telling the player: "Q", or "LEFT CTRL OR C".
        public static string Name(Act act, bool all = false)
        {
            var mine = Keys[(int)act];
            return mine.Length == 0 ? "NOTHING" : all ? string.Join(" OR ", System.Array.ConvertAll(mine, Called)) : Called(mine[0]);
        }

        static string Called(int key)
        {
            foreach (var (code, name) in OnMouse) if (code == key) return name;
            // Letters are where they are on the player's own keyboard.
            if (!Dev.Running && (Key)key is >= Key.A and <= Key.Z && Keyboard.current?[(Key)key].displayName is { Length: 1 } letter && char.ToUpperInvariant(letter[0]) is >= 'A' and <= 'Z') return letter.ToUpperInvariant();
            return Regex.Replace(((Key)key).ToString().Replace("Digit", ""), "(?<=[a-z])(?=[A-Z0-9])", " ").ToUpperInvariant();
        }

        static bool Down(int key, bool down)
        {
            if (key < LeftMouse) return Keyboard.current is { } k && (down ? k[(Key)key].wasPressedThisFrame : k[(Key)key].isPressed);
            if (Mouse.current is not { } m) return false;
            // The wheel only ever goes by.
            if (key >= WheelUp) return down && (key == WheelUp ? m.scroll.ReadValue().y > 0 : m.scroll.ReadValue().y < 0);
            var button = key switch { LeftMouse => m.leftButton, RightMouse => m.rightButton, 1002 => m.middleButton, 1003 => m.backButton, _ => m.forwardButton };
            return down ? button.wasPressedThisFrame : button.isPressed;
        }

        /// Whatever's just been pressed, if it's anything you can have: not Escape, nor the console's key.
        public static int? Any()
        {
            foreach (var (key, _) in OnMouse) if (Down(key, true)) return key;
            if (Keyboard.current is { } k)
                foreach (var one in k.allKeys)
                    if (one != null && one.wasPressedThisFrame && one.keyCode is not (Key.Escape or Key.Backquote) && Real((int)one.keyCode)) return (int)one.keyCode;
            return null;
        }
    }
}
