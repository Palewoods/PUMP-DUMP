using UnityEngine;
using UnityEngine.InputSystem;

namespace PumpDump
{
    public enum Act { Jump, Dash, Slide, Fire, Heart, Melee, Weapon1, Weapon2, Weapon3, Weapon4, Weapon5, Next, Previous, Reload, View, Restart, Grapple, Hang, Count }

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
            var k = Keyboard.current;
            var m = Mouse.current;
            var g = Gamepad.current;
            bool On(UnityEngine.InputSystem.Controls.ButtonControl b) => b != null && (down ? b.wasPressedThisFrame : b.isPressed);
            return act switch
            {
                Act.Jump => On(k?.spaceKey) || On(g?.buttonSouth),
                Act.Dash => On(k?.leftShiftKey) || On(g?.rightShoulder),
                Act.Slide => On(k?.leftCtrlKey) || On(k?.cKey) || On(g?.buttonEast),
                Act.Fire => On(m?.leftButton) || On(g?.rightTrigger),
                Act.Heart => On(k?.qKey) || On(g?.dpad.down),
                Act.Melee => On(k?.fKey) || On(g?.rightStickButton),
                Act.Weapon1 => On(k?.digit1Key),
                Act.Weapon2 => On(k?.digit2Key),
                Act.Weapon3 => On(k?.digit3Key),
                Act.Weapon4 => On(k?.digit4Key),
                Act.Weapon5 => On(k?.digit5Key),
                Act.Next => On(g?.buttonNorth) || (down && m != null && m.scroll.ReadValue().y < 0),
                Act.Previous => down && m != null && m.scroll.ReadValue().y > 0,
                Act.Reload => On(k?.rKey) || On(g?.buttonWest),
                Act.View => On(k?.vKey) || On(g?.dpad.up),
                Act.Restart => On(k?.backspaceKey) || On(g?.selectButton),
                Act.Grapple => On(k?.eKey) || On(m?.backButton) || On(g?.leftShoulder),
                Act.Hang => On(m?.rightButton) || On(g?.leftTrigger),
                _ => false,
            };
        }

        public static Vector2 Move()
        {
            var v = ScriptMove;
            if (!Dev.Running && Keyboard.current is { } k)
                v += new Vector2((k.dKey.isPressed ? 1 : 0) - (k.aKey.isPressed ? 1 : 0), (k.wKey.isPressed ? 1 : 0) - (k.sKey.isPressed ? 1 : 0));
            if (!Dev.Running && Gamepad.current is { } g) v += g.leftStick.ReadValue();
            return Vector2.ClampMagnitude(v, 1);
        }

        /// This frame's turn, radians: x right, y up.
        public static Vector2 Look(float dt)
        {
            var turn = Vector2.zero;
            if (Dev.Running) return turn;
            if (Mouse.current is { } m) turn = m.delta.ReadValue() * (0.0022f * Settings.Sensitivity);
            if (Gamepad.current is { } g)
            {
                var stick = g.rightStick.ReadValue();
                stick *= stick.magnitude; // small tilts aim finely
                turn += new Vector2(stick.x * 3.2f, stick.y * 2.2f) * (dt * Settings.Sensitivity);
            }
            return turn;
        }
    }

    /// The player's preferences, kept between sessions.
    public static class Settings
    {
        /// Weapons held up the middle of the screen instead of to the right.
        public static bool CentredWeapon { get => PlayerPrefs.GetInt("centred", 0) == 1; set => PlayerPrefs.SetInt("centred", value ? 1 : 0); }
        public static float Sensitivity { get => PlayerPrefs.GetFloat("sensitivity", 1); set => PlayerPrefs.SetFloat("sensitivity", value); }
        public static float Music { get => PlayerPrefs.GetFloat("music", 0.8f); set => PlayerPrefs.SetFloat("music", value); }
        public static float Volume { get => PlayerPrefs.GetFloat("volume", 0.8f); set { PlayerPrefs.SetFloat("volume", value); AudioListener.volume = value; } }
    }
}
