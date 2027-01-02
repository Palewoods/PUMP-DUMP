using UnityEngine;

namespace PumpDump
{
    /// Every level has a calm tune and a fight tune, the same length and played in step, so one can turn into the other
    /// at any moment. See tools/music.py.
    public class Music : MonoBehaviour
    {
        const float Loudest = 0.45f, Cool = 4;
        /// Any faster than this and the guitars get filthy.
        const int Racing = 100;
        /// By level. Training has the first one to itself.
        public static readonly string[] Sets = { "Foundry", "Forest", "Suburbs", "Yard", "Ship", "Rooftops", "Foundry", "Foundry" };

        AudioSource calm, fight;
        AudioLowPassFilter calmWall, fightWall;
        string set = "";
        bool filthy;
        float fade, sinceFight = 99, open = 1;
        /// 0 calm, 1 fighting.
        public float Heat { get; private set; }
        public string Now => $"{set} {Heat:0.0} {(fight.clip ? fight.clip.name : "")}";

        void Awake()
        {
            (calm, calmWall) = Make("Calm");
            (fight, fightWall) = Make("Fight");
        }

        (AudioSource, AudioLowPassFilter) Make(string name)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform);
            var source = go.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = true;
            source.volume = 0;
            source.priority = 0;
            return (source, go.AddComponent<AudioLowPassFilter>());
        }

        void Update()
        {
            var game = Game.I;
            var screen = game.Menu.Current;
            var dt = Mathf.Min(Time.unscaledDeltaTime, 0.1f);

            // Looking at the settings or controls changes nothing: hear them where you are.
            var want = screen switch
            {
                Menu.Screen.Title or Menu.Screen.Levels or Menu.Screen.HeartRate => "Title",
                Menu.Screen.Settings or Menu.Screen.Controls when set != "" => set,
                _ => game.City && game.City.Below ? Sets[0] : game.Tower ? game.Tower.Now.plan.music : Sets[game.LevelIndex],
            };
            // The title tune is there both ways at once, and follows whichever heart rate you're looking at.
            var tiers = Kit.I.heart.tiers;
            var racing = tiers[screen == Menu.Screen.HeartRate && game.Menu.Selected < tiers.Length ? game.Menu.Selected : game.TierIndex].bpm > Racing || game.Heart is { hyper: true };
            var same = want == set && (set == "Title" || filthy == racing);
            fade = Mathf.MoveTowards(fade, same && !(game.Ritual && game.Playing) ? 1 : 0, dt / 0.7f);
            if (!same && fade <= 0) Put(want, racing);

            sinceFight += dt;
            if (game.Playing && Fighting(game)) sinceFight = 0;
            if (set == "Title") sinceFight = racing ? 0 : 99;
            else if (screen is Menu.Screen.Died or Menu.Screen.Cleared or Menu.Screen.Upgrade) sinceFight = 99;
            Heat = Mathf.MoveTowards(Heat, sinceFight < Cool ? 1 : 0, dt / (sinceFight < Cool ? 0.5f : 2.5f));

            // Behind a wall when you're paused, dead, or your heart has stopped.
            var shut = set != "Title" && (screen is Menu.Screen.Paused or Menu.Screen.Died || (game.Playing && game.Heart.Flatlined));
            open = Mathf.MoveTowards(open, shut ? 0 : 1, dt * 3);
            calmWall.cutoffFrequency = fightWall.cutoffFrequency = 350 * Mathf.Pow(63, open);

            var volume = Loudest * Settings.Music.Value * (1 - game.Hush) * fade * Mathf.Lerp(0.6f, 1, open);
            // Out of the way of your own guns.
            if (game.Playing) volume *= Mathf.Lerp(0.5f, 1, game.Weapons.sinceShot / 0.3f);
            calm.volume = volume * Mathf.Cos(Heat * Mathf.PI / 2);
            fight.volume = volume * Mathf.Sin(Heat * Mathf.PI / 2);
        }

        static bool Fighting(Game game)
        {
            if (game.Weapons.sinceShot < 1 || game.Health.sinceHurt < 1 && !game.Heart.Flatlined) return true;
            foreach (var target in Target.All) if (target is Hunter { Angry: true } or Customer { Now: Customer.Part.Fighting }) return true;
            return false;
        }

        void Put(string name, bool racing)
        {
            (set, filthy, Heat, sinceFight) = (name, racing, 0, 99);
            var at = AudioSettings.dspTime + 0.1;
            foreach (var (source, clip) in new[] { (calm, name == "Title" ? name : name + "Calm"), (fight, name == "Title" ? "TitleFuzz" : name + (racing ? "FightFuzz" : "Fight")) })
            {
                source.Stop();
                source.clip = System.Array.Find(Kit.I.music, m => m.name == clip);
                if (source.clip) source.PlayScheduled(at);
            }
        }
    }
}
