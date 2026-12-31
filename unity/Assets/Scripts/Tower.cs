using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// One floor of the tower, on paper.
    public class Floor
    {
        /// What's over its lift doors, and what Tom Morrow says about it on the way up.
        public string name, words;
        /// How far along the level it's built, and where on it the lift out is (as drawn).
        public float along, end;
        public Mood mood;
        public string music = "Foundry";
        public System.Action<LevelBuilder> build;
        /// What runs it.
        public System.Type kind = typeof(Storey);
        /// Everybody who works on it.
        public (int look, Vector3 at)[] staff = { };
        /// Where you come back to on it, besides its lift.
        public Vector3[] stops = { };
        /// Spare hearts, hidden.
        public Vector3[] hearts = { };
        /// And the odd weapon.
        public (string odd, Vector3 at)[] secrets = { };
    }

    /// One floor of the tower, with you on it.
    public class Storey : MonoBehaviour
    {
        public Floor plan;
        public readonly List<Hunter> staff = new();
        public string Prompt { get; protected set; }
        /// The lift out opens.
        public virtual bool Done => staff.TrueForAll(h => !h.Alive || h.Harmless || h.Dormant);
        /// Whoever it's all about, and how much of them is left.
        public virtual (string name, float share)? Bar => null;
        /// Where your eyes are, while they aren't yours to move. There's nothing in your hands either.
        public (Vector3 at, Quaternion turn)? Eyes { get; protected set; }
        /// A place on it, from where it's drawn.
        public Vector3 At(float x, float y, float z) => V(x, y, z) + Vector3.forward * plan.along;
        protected static Player You => Game.I.Player;

        /// Once, before anybody's on it.
        public virtual void Prepare() { }
        /// The doors have opened, or you've come back to one of its stops.
        public virtual void Enter(Vector3 at) { foreach (var hunter in staff) hunter.Rouse(false); }
        public virtual void Tick(float dt) { }
        /// The doors have shut behind you.
        public virtual void Leave() { foreach (var hunter in staff) hunter.Leave(); }
    }

    /// Two leaves that slide apart, and stop you while they haven't.
    public class LiftDoors : MonoBehaviour
    {
        const float Half = 24, Quick = 2.2f;
        public bool open;
        Transform[] leaves;
        float gap;
        public bool Shut => gap <= 0;

        public static LiftDoors Put(Transform parent, Vector3 at)
        {
            var doors = new GameObject("Doors").AddComponent<LiftDoors>();
            doors.transform.SetParent(parent, false);
            doors.transform.position = at;
            doors.leaves = new Transform[2];
            for (var i = 0; i < 2; i++)
            {
                var leaf = new GameObject("Metal") { layer = World.Layer }.transform;
                leaf.SetParent(doors.transform, false);
                var box = leaf.gameObject.AddComponent<BoxCollider>();
                (box.center, box.size) = (Vector3.up * 57, new(48, 114, 5));
                Instantiate(Kit.I.Prop("LiftLeaf"), leaf);
                leaf.localRotation = Quaternion.Euler(0, 180 * i, 0);
                doors.leaves[i] = leaf;
            }
            doors.Set();
            return doors;
        }

        void Set()
        {
            for (var i = 0; i < 2; i++) leaves[i].localPosition = Vector3.left * ((i == 0 ? 1 : -1) * (Half + gap * 46));
        }

        public void Tick(float dt)
        {
            var to = open ? 1 : 0;
            if (Mathf.Approximately(gap, to)) return;
            if (gap is 0 or 1) Sfx.At("Groan", transform.position, 0.4f);
            gap = Mathf.MoveTowards(gap, to, dt * Quick);
            Set();
            if (gap is 0 or 1) Sfx.At("Clank", transform.position, 0.35f);
        }
    }

    /// Morrow's Tower: seven floors, no two alike, and a lift from each to the next. The lift doesn't go anywhere. You walk into
    /// one, its doors shut, and you're stood in the next one along with everything else changed.
    public class Tower : MonoBehaviour
    {
        /// How long the doors stay shut, and when in all that you're moved.
        const float Ride = 6.5f, Swap = 1.2f;
        /// Half the lift, inside.
        public const float Wide = 80, Deep = 88;

        readonly List<Storey> storeys = new();
        /// By floor: the doors you leave each one through, and arrive on it through.
        readonly List<(LiftDoors out_, LiftDoors in_)> doors = new();
        int here;
        float riding = -1;
        bool spoke;
        AudioSource muzak;

        public Storey Now => storeys[here];
        public int Here => here;
        public bool Riding => riding >= 0;
        /// The lift out, unless there's nowhere further up.
        public Vector3? Lift => here < storeys.Count - 1 ? Now.At(0, 0, Now.plan.end) : null;
        public bool Open => Now.Done || Cheats.Free;
        public string Prompt => Riding ? Now.plan.name : Open && here < storeys.Count - 1 && Now.Prompt == null ? "THE LIFT'S HERE" : Now.Prompt;

        public static Tower Begin(LevelBuilder built)
        {
            var tower = new GameObject("Tower").AddComponent<Tower>();
            for (var i = 0; i < Levels.Floors.Length; i++)
            {
                var plan = Levels.Floors[i];
                var root = built.parts[i].root;
                var storey = (Storey)root.gameObject.AddComponent(plan.kind);
                storey.plan = plan;
                tower.storeys.Add(storey);
                LiftDoors Doors(float z) => LiftDoors.Put(root, storey.At(0, 0, z));
                var last = i == Levels.Floors.Length - 1;
                tower.doors.Add((last ? null : Doors(plan.end + Deep + Thick / 2), i == 0 ? null : Doors(-Deep - Thick / 2)));
                // The other side of each never opens.
                if (!last) Doors(plan.end - Deep - Thick / 2);
                if (i > 0) Doors(Deep + Thick / 2);
            }
            var k = 0;
            foreach (var hunter in Game.I.Crowd)
            {
                while (k + 1 < tower.storeys.Count && hunter.Feet.z > Levels.Floors[k + 1].along - 200) k++;
                tower.storeys[k].staff.Add(hunter);
                hunter.Sleep();
            }
            foreach (var storey in tower.storeys)
            {
                storey.Prepare();
                storey.gameObject.SetActive(false);
            }
            tower.muzak = tower.gameObject.AddComponent<AudioSource>();
            (tower.muzak.loop, tower.muzak.clip) = (true, System.Array.Find(Kit.I.sounds, s => s.name == "Muzak"));
            return tower;
        }

        static int Of(Vector3 at)
        {
            var i = Levels.Floors.Length - 1;
            while (i > 0 && at.z < Levels.Floors[i].along - 200) i--;
            return i;
        }

        /// Somewhere you'd got to, or the front door.
        public void Resume(Vector3 at)
        {
            Show(Of(at));
            if (doors[here].in_) doors[here].in_.open = true;
            Now.Enter(at);
        }

        void Show(int floor)
        {
            storeys[here].gameObject.SetActive(false);
            here = floor;
            Now.gameObject.SetActive(true);
            Game.Dress(Now.plan.mood);
            Physics.SyncTransforms();
        }

        /// For looking at one without going through the rest.
        public void Skip(int floor)
        {
            Now.Leave();
            var at = Levels.Floors[floor].along * Vector3.forward + Vector3.up;
            Game.I.Player.Place(floor == 0 ? Game.I.Level.spawn : at);
            Resume(Game.I.Player.State.position);
        }

        public void Tick(float dt)
        {
            foreach (var (a, b) in doors)
            {
                if (a) a.Tick(dt);
                if (b) b.Tick(dt);
            }
            var player = Game.I.Player;
            var volume = Riding ? Mathf.Clamp01(Mathf.Min(riding, Ride - riding) * 1.5f) : 0;
            muzak.volume = 0.5f * volume * Settings.Music.Value;
            if (!Riding)
            {
                Now.Tick(dt);
                if (doors[here].out_ is not { } way) return;
                if (Open && !way.open)
                {
                    way.open = true;
                    Sfx.At("Chime", way.transform.position);
                }
                var off = player.State.position - Now.At(0, 0, Now.plan.end);
                if (!Open || Mathf.Abs(off.x) > Wide || Mathf.Abs(off.z) > Deep - 20 || Mathf.Abs(off.y) > 100) return;
                (riding, spoke) = (0, false);
                way.open = false;
                return;
            }
            var before = riding;
            // Not until the doors are shut.
            if (before > 0 || doors[here].out_.Shut) riding += dt;
            if (before == 0 && riding > 0)
            {
                Now.Leave();
                player.Shake(0.35f);
                Sfx.Play("Groan", 0.6f);
                if (muzak.clip) muzak.Play();
            }
            if (before < Swap && riding >= Swap)
            {
                var way = storeys[here + 1].At(0, 0, 0) - Now.At(0, 0, Now.plan.end);
                player.Through(Quaternion.identity, at => at + way);
                Show(here + 1);
                player.Home = Now.At(0, 1, 0);
            }
            if (riding > 2 && !spoke)
            {
                spoke = true;
                Sfx.Play("Tannoy", 0.7f);
                Hunter.Shout(Now.plan.words, true);
            }
            if (riding < Ride) return;
            riding = -1;
            muzak.Stop();
            Sfx.Play("Chime");
            doors[here].in_.open = true;
            Now.Enter(player.State.position);
        }
    }
}
