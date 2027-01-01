using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.AI;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Why you're in the City. Tom Morrow's in the tower, and when you get to its doors he shuts them. There's an old line that
    /// runs underneath, which everybody's been told isn't there; you used to sell watches on it. It's under an armoured car and
    /// behind a gate that wants the stationmaster's hand, and he pawned that.
    public partial class City
    {
        /// How near the doors you get before they're shut, how long that takes, and how long the arcade's do to open.
        const float Nearly = 620, Drops = 1.1f, Opens = 2.4f;
        /// How long he goes on for, and how long the lift takes to get going.
        const float Spoken = 15.5f, Going = 5.2f;

        static readonly (float when, string words)[] Shutting =
        {
            (1.3f, "GOOD EVENING, LESTER. WE'RE CLOSED"), (5, "NOBODY IN AND NOBODY OUT. I'VE HAD IT WELDED"), (9, "AND DON'T GO LOOKING FOR THE OTHER WAY IN. I HAD IT FILLED IN"), (13, "I SHOULDN'T HAVE SAID THAT"),
        };
        static readonly (float when, string words)[] Rising = { (0.6f, "SOMEBODY'S IN THE STAFF LIFT, MR. MORROW"), (3, "WELL, WHAT FLOOR DID HE PRESS?") };

        /// The foot of the tower's doors, which is kept to say that they're shut.
        public static readonly Vector3 Sealed = Levels.Before(0, Levels.PlazaDeep - 50);
        static Vector3 Hand => Needs[0].at;

        public static readonly Lock[] Needs =
        {
            new()
            {
                piece = Piece.Hand, whose = "THE STATIONMASTER", hint = "HE PAWNED IT. LIFELINE, ON THE HIGH STREET. THE ARCADE'S QUICKEST", at = V(440, 0, -4100), gate = Levels.StationGate, wide = 180, high = 140,
                ambush = new[] { (14, V(40, 0, -4250)), (13, V(-120, 0, -3750)), (13, V(200, 0, -4700)), (21, V(-60, 0, -3500)), (13, V(150, 0, -4800)), (14, V(360, 0, -6750)), (13, V(420, 0, -7000)) },
            },
        };

        public static readonly Clue[] Words =
        {
            new() { at = V(-165, 70, Levels.Shut + 22), title = "HIGH STREET CLOSED", words = "STAFF AWARDS TONIGHT. ATTENDANCE IS COMPULSORY. STAGE DOOR, UP THE ALLEY ON THE LEFT" },
            new() { at = V(308, 66, -4012), title = "LIFELINE PAWN", words = "WE OPEN WHEN EVERYBODY ELSE SHUTS. NO WATCHES FROM L. DAY. NOT AFTER LAST TIME" },
            new() { at = V(Levels.FromStreet + 138, 70, Levels.Shut + 15), title = "MORROW ARCADE", words = "SHUT FOR THE AWARDS. SO ARE THE POLICE. PLEASE HOLD ANY CRIMES UNTIL MORNING" },
            new() { at = Levels.Before(0, Levels.PlazaDeep - 30, 70), title = "BY ORDER OF T. MORROW", words = "THIS BUILDING IS SEALED. STAFF MAY LEAVE WHEN THEY'RE DEAD, BY THE USUAL DOOR" },
            new() { at = V(-745, 66, Levels.Down + 22), title = "TO WHOM IT MAY CONCERN", words = "THE OLD METRO SHUT IN 1959. IT DIDN'T RUN UNDER THE TOWER. THE STATIONMASTER'S HAND WOULDN'T OPEN IT, AND HE HASN'T GOT IT" },
            new() { at = V(806, 50, -5680), title = "THE CUSTODY BOOK", words = "STATIONMASTER, HELD FOR REMEMBERING A RAILWAY. LET GO, ONE HAND SHORT. HE'D PAWNED IT FOR BAIL" },
            new() { at = V(542, 50, -4080), title = "THE PLEDGE BOOK", words = "ONE HAND, RAILWAY, 1959. ONE WEDDING RING, WITH FINGER. ONE LESTER DAY: OWES FOUR POUNDS. WRITTEN OFF, TUESDAY" },
            new() { at = V(-1095, Levels.Hall + 60, -9790), title = "CIRCLE LINE", words = "GOES ALL THE WAY ROUND AND COMES BACK UNDER THE TOWER. IT DOESN'T STOP THERE. NIGHT SHIFT, PLEASE JUMP" },
        };

        class Blind
        {
            public Transform leaf;
            public float down;
            public bool shut;
        }
        /// The tower's, and then the ones that go up when it comes down.
        readonly List<Blind> blinds = new();
        LiftDoors lift, far;
        /// Since he shut the doors, and since the lift's shut on you; under 0 until then.
        float closing = -1, going = -1;

        static bool Has(Vector3 what) => Game.I.Taken.Contains(what);
        static bool Armed => Game.I.Weapons.Has(WeaponKind.Launcher);
        bool Down => Has(Levels.StationGate);

        public override bool Out => Now == Stage.Office;
        public override string Done => Game.I.Level.done;
        protected override Clue[] Clues => Words;
        /// The dock and the street are wide.
        public override float Beside => Now == Stage.Town && Game.I.Player.State.position.z < 4700 ? 450 : 250;

        public override (string what, string how) Aim
        {
            get
            {
                var z = Game.I.Player.State.position.z;
                if (!Has(Sealed)) return ("TOM MORROW'S IN THE TOWER. YOU CAN SEE IT FROM HERE", z > 7000 ? "THE FRONT DOORS ARE ACROSS THE SQUARE, ON THE RIGHT" : z > 2700 ? "THE STREET'S SHUT AT THE END. THERE'S A STAGE DOOR, UP THE ALLEY" : "THROUGH THE DOCK, AND UP THE HIGH STREET");
                const string old = "THE OLD METRO RUNS UNDER THE TOWER. YOU SOLD WATCHES ON IT";
                if (Blocked && !Armed) return (old, "THE ARMOURED CAR'S PARKED ON IT. THE POLICE HAVE ROCKETS, IN THE ARCADE");
                if (!Has(Hand)) return (old, "ITS GATE WANTS THE STATIONMASTER'S HAND. IT'S IN PAWN, ON THE HIGH STREET");
                if (Blocked) return ("YOU'VE GOT A HAND AND A ROCKET", "MOVE THE ARMOURED CAR. IT'S ACROSS THE SQUARE");
                return Down ? ("THERE'S ONE MORE TRAIN", "IT GOES THE LONG WAY ROUND, AND COMES BACK UNDERNEATH HIM") : ("THE WAY DOWN'S CLEAR", "SHOW THE GATE THE HAND");
            }
        }

        public override Vector3? Goal
        {
            get
            {
                var level = Game.I.Level;
                var at = Game.I.Player.State.position;
                switch (Now)
                {
                    case Stage.Office: return level.exit;
                    case Stage.Waiting: return arrived ? Levels.Aboard(0, 0, 0, -280) : V(Levels.Gate, Levels.Metro, -12000);
                    case Stage.Town: break;
                    default:
                        foreach (var stop in level.stops) if (Where(stop) == Place.Train && stop.z > at.z + 40) return stop;
                        return Levels.Aboard(5, 30, 0, 60);
                }
                if (!Has(Sealed)) return Sealed;
                if (Blocked && !Armed) return level.guns[0].at;
                if (!Has(Hand)) return Hand;
                return Blocked ? V(Levels.Gate, 0, Levels.Down + 420) : Down ? V(Levels.Gate, Levels.Metro, -11300) : Levels.StationGate;
            }
        }

        /// A steel blind that rolls up into what's over it. `foot`: the middle of the way it's across; `yaw`: the way it looks.
        Blind Hung(Transform on, Vector3 foot, float yaw, float wide, float high, bool shut, string says)
        {
            var leaf = new GameObject("Blind").transform;
            leaf.SetParent(on, false);
            leaf.SetPositionAndRotation(foot + Vector3.up * high, Quaternion.Euler(0, yaw + 180, 0));
            Gate.Slab(leaf, wide, "Corrugated", -high, 0, 10);
            Gate.Slab(leaf, wide, "Hazard", -high, -high + 14, 13);
            var sign = Paint.Sign(says, "Head", new Color(0.75f, 0.68f, 0.55f));
            sign.transform.SetParent(leaf, false);
            sign.transform.localPosition = new(0, -high * 0.42f, -6.6f);
            sign.transform.localScale = Vector3.one * Mathf.Min(high * 0.16f, wide * 0.11f);
            var way = leaf.gameObject.AddComponent<NavMeshObstacle>();
            (way.carving, way.center, way.size) = (true, Vector3.down * high / 2, new(wide, high, 30));
            var it = new Blind { leaf = leaf, shut = shut, down = shut ? 1 : 0 };
            blinds.Add(it);
            Roll(it);
            return it;
        }

        static void Roll(Blind it)
        {
            it.leaf.localScale = new(1, Mathf.Max(it.down, 0.05f), 1);
            it.leaf.GetComponent<NavMeshObstacle>().enabled = it.down > 0.5f;
        }

        void Shutter()
        {
            var shut = Has(Sealed);
            Hung(plaza, Levels.Before(0, Levels.PlazaDeep - 46), -90, 232, 262, shut, "SEALED");
            Hung(town, V(Levels.FromStreet, 0, Levels.Shut - 8), 180, 250, 200, !shut, "SHUT");
            Hung(town, V(Levels.FromSquare, 0, Levels.Front + 8), 0, 250, 200, !shut, "SHUT");
            Hung(town, Levels.Pawn + new Vector3(6, 0, 0), -90, 84, 108, !shut, "NOT YET");
            lift = LiftDoors.Put(office, V(0, 0, Levels.StaffLift + PumpDump.Tower.Deep + Thick / 2));
            far = LiftDoors.Put(office, V(0, 0, Levels.StaffLift - PumpDump.Tower.Deep - Thick / 2));
            var crowd = Game.I.Crowd;
            for (var i = First; i < First + Levels.OnDuty; i++) if (!shut) crowd[i].Sleep();
            ToldAt = Game.I.Clock;
        }

        /// Where in the level's people the ones start who are only about once the city's shut: last, but for the ambush.
        static int First => Needs[0].first - Levels.OnDuty;

        static void Say((float when, string words)[] script, float then, float now)
        {
            foreach (var (when, words) in script)
            {
                if (then > when || now <= when) continue;
                Sfx.Play("Tannoy");
                Hunter.Shout(words, true);
            }
        }

        /// Up to the doors, and down it comes.
        void Close(float dt, Vector3 at)
        {
            if (!Has(Sealed) && Movement.Flat(at - Sealed).magnitude < Nearly) Seal(at);
            if (closing >= 0)
            {
                var then = closing;
                closing += dt;
                Say(Shutting, then, closing);
                if (then < Spoken && closing >= Spoken)
                {
                    ToldAt = Game.I.Clock;
                    Sfx.Play("Chime");
                }
            }
            for (var i = 0; i < blinds.Count; i++)
            {
                var it = blinds[i];
                var to = it.shut ? 1 : 0;
                if (it.down == to) continue;
                it.down = Mathf.MoveTowards(it.down, to, dt / (it.shut ? Drops : Opens));
                Roll(it);
                if (it.down != 1) continue;
                Sfx.At("Boom", it.leaf.position, 0.8f);
                Sfx.At("Clank", it.leaf.position);
                Game.I.Player.Shake(0.9f);
                for (var k = -4; k <= 4; k++) Fx.I.Dust(Sealed + new Vector3(-10, 6, k * 26), Vector3.left, true);
            }
        }

        void Seal(Vector3 at)
        {
            var game = Game.I;
            game.Taken.Add(Sealed);
            closing = 0;
            foreach (var it in blinds) it.shut = it == blinds[0];
            Sfx.At("Groan", Sealed + Vector3.up * 200);
            for (var i = 0; i < Levels.OnDuty; i++) game.Crowd[First + i].Rouse(i < 4);
            game.Save(Levels.Before(0, Levels.PlazaDeep - 480, 1));
        }

        /// The staff lift: it opens when it sees you, and shuts once you're in.
        void Rise(float dt, Vector3 at)
        {
            var off = Movement.Flat(at - Game.I.Level.exit.Value);
            lift.open = going < 0 && off.magnitude < 460 && at.y > -60;
            lift.Tick(dt);
            if (going < 0) return;
            var then = going;
            going += dt;
            Say(Rising, then, going);
            if (then < 1 && going >= 1) Sfx.Play("Groan", 0.7f);
            if (going > 1) Game.I.Player.Shake(0.05f);
            Game.I.Dark = Mathf.Clamp01((going - Going + 1) * 1.1f);
        }

        public override bool Left()
        {
            if (going >= 0) return going > Going;
            var off = Game.I.Player.State.position - Game.I.Level.exit.Value;
            if (Mathf.Abs(off.x) > 60 || Mathf.Abs(off.z) > 60) return false;
            going = 0;
            Sfx.Play("Chime");
            return false;
        }

        /// Dev and tests: to the tower's doors; then to where they've been shut; then with everything that's needed, at the top of
        /// the station's steps.
        public override void Skip(int to)
        {
            var game = Game.I;
            if (to == 0)
            {
                game.Player.Place(Levels.Before(0, Levels.PlazaDeep - Nearly - 150, 1), Mathf.PI / 2);
                return;
            }
            if (!Has(Sealed)) Seal(Sealed);
            closing = Spoken;
            if (to == 1) return;
            game.Taken.Add(Hand);
            if (armoured.Alive) armoured.Wreck(true);
            game.Player.Place(V(Levels.Gate, 1, Levels.Down + 200));
        }
    }
}
