using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// What goes on in Morrow Heights: what you've found out about the man on the close, what he has to say for himself, and
    /// the lockdown once he's said it. How far you've got is kept with what you've picked up, by place.
    public class Estate : MonoBehaviour
    {
        enum Part { Looking, Knocking, Talking, Out }

        /// How near you have to be to read something, how squarely you have to look at it, and how long he takes over a line.
        const float Near = 125, Squarely = 26, Line = 3, Knock = 1.5f, Takes = 1.3f;
        /// This long on the close and your heart gives you the house.
        const float Stumped = 75;

        static readonly string[] Lines =
        {
            "LESTER. YOU LOOK... LISTEN. YOU'RE UP AND ABOUT",
            "IT WASN'T PERSONAL. TOM CALLED IN A FAVOUR",
            "HE GAVE ME THE HOUSE. IT HAS A DISHWASHER, LESTER",
            Ship,
            "SO. ARE WE SQUARE?",
            "I PRESSED THE BUTTON WHEN YOU KNOCKED. SORRY. HABIT",
        };
        const string Ship = "HE SAILS TONIGHT. FROM THE YARD. THAT'S ALL I KNOW";
        static readonly (float when, string words)[] Calls =
        {
            (1.5f, "ATTENTION, MORROW HEIGHTS. THERE IS A DEAD MAN ON HANDSHAKE CLOSE. THIS IS A LOCKDOWN"),
            (9, "RESIDENTS WILL STAY INDOORS. SHOOTING FROM WINDOWS IS PERMITTED UNDER BYLAW FOUR"),
            (17, "WOULD WHOEVER PARKED THE VAN IN THE MAIN GATE PLEASE MOVE IT. WE CAN'T SHUT IT"),
        };

        class Leaf
        {
            public Heights.Leaf plan;
            public Transform slab;
            public Collider box;
            public NavMeshObstacle way;
            /// 1 when it's shut.
            public float share;
        }

        Part part;
        Hunter nick;
        Transform door;
        readonly List<Leaf> leaves = new();
        readonly List<GameObject> late = new();
        /// Seconds into whatever's happening, how far his door's open, and how long you've been wandering about on the close.
        float since, open, wandered;
        int line, called;
        /// What's in his case, once there's nobody to tell you; and until when you're reading it.
        float ticket;

        public bool Out => part == Part.Out;
        /// What's in front of you, if it can be read.
        public Heights.Clue Reading { get; private set; }
        /// When what you're after last changed.
        public float ToldAt { get; private set; }
        public string Done => nick.Alive ? "YOU GOT OUT. SO DID NICK" : "YOU GOT OUT. NICK DIDN'T";
        static readonly Heights.Clue Case = new() { title = "IN HIS CASE", words = "ONE TICKET. THE GOOD MORROW, TONIGHT, FROM THE YARD. IT'S IN TOM'S NAME" };

        static bool Known(Heights.Clue clue) => Game.I.Taken.Contains(clue.at);
        static int Knows
        {
            get
            {
                var all = 0;
                for (var i = 0; i < Heights.Telling; i++) if (Known(Heights.Clues[i])) all++;
                return all;
            }
        }
        static bool OnClose(Vector3 at) => Mathf.Abs(at.x) < 1500 && at.z > 4700;

        /// What you're doing, and what you've got to go on.
        public (string what, string how) Aim
        {
            get
            {
                if (Out) return (Game.I.Level.leave, null);
                var what = "SOMEBODY ON HANDSHAKE CLOSE GOT PAID FOR YOU";
                if (Knows == 0) return (what, "WHICH HOUSE? START WITH THE MAIL");
                var how = "";
                for (var i = 0; i < Heights.Telling; i++) how += (i > 0 ? "  -  " : "") + (Known(Heights.Clues[i]) ? Heights.Clues[i].tells : "?");
                return ("HIS HOUSE, ON HANDSHAKE CLOSE", how);
            }
        }

        /// Where your heart wants to be: whatever's nearest that you don't know yet, then the gate, then him, then out.
        public Vector3? Goal
        {
            get
            {
                var game = Game.I;
                var from = game.Player.State.position;
                if (Out) return game.Level.exit;
                if (!OnClose(from))
                {
                    Heights.Clue next = null;
                    for (var i = 0; i < Heights.Telling; i++)
                    {
                        var clue = Heights.Clues[i];
                        if (!Known(clue) && (next == null || Vector3.Distance(from, clue.at) < Vector3.Distance(from, next.at))) next = clue;
                    }
                    if (next != null) return Floor(next.at);
                    if (game.Shut is { Carried: false } gate) return gate.plan.at;
                }
                // It won't tell you which one, unless you've been round and round.
                return wandered > Stumped ? Heights.Nicks.Of(0, 12, 60) : from.z > 5500 ? null : new Vector3(0, 0, 5800);
            }
        }

        static Vector3 Floor(Vector3 at) => World.CastRay(at, Vector3.down * 200, out var hit) ? at + Vector3.down * 200 * hit.fraction : at;

        public static Estate Begin(Transform parent)
        {
            var it = new GameObject("Estate").AddComponent<Estate>();
            it.transform.SetParent(parent, false);
            var game = Game.I;
            it.nick = game.Crowd[Heights.Nick];
            it.part = game.Taken.Contains(Heights.Nicks.at) ? Part.Out : Part.Looking;
            it.ToldAt = game.Clock;

            it.door = Instantiate(Kit.I.Prop("FrontDoor"), it.transform).transform;
            it.door.position = Heights.Nicks.Of(-31, 12, 124);
            var box = new GameObject("Box") { layer = World.Layer }.AddComponent<BoxCollider>();
            box.transform.SetParent(it.transform, false);
            box.transform.SetPositionAndRotation(Heights.Nicks.Of(0, 58, 124), Quaternion.Euler(0, Heights.Nicks.yaw, 0));
            box.size = new(68, 92, 6);
            it.shut = box;
            it.hang = it.door.rotation;
            it.open = it.Out ? 1 : 0;

            foreach (var plan in Heights.Leaves)
            {
                var slab = new GameObject("Leaf").transform;
                slab.SetParent(it.transform, false);
                slab.rotation = Quaternion.Euler(0, plan.across ? 0 : 90, 0);
                Gate.Slab(slab, plan.wide, "Corrugated", 0, plan.high, 12);
                Gate.Slab(slab, plan.wide, "Hazard", plan.high * 0.3f, plan.high * 0.3f + 14, 15);
                var way = slab.gameObject.AddComponent<NavMeshObstacle>();
                (way.carving, way.center, way.size) = (true, Vector3.up * plan.high / 2, new(plan.wide, plan.high, 32));
                it.leaves.Add(new Leaf { plan = plan, slab = slab, box = slab.GetComponentInChildren<Collider>(), way = way, share = plan.opens != it.Out ? 1 : 0 });
            }
            void Put(string name, Vector3 at, float yaw, Vector3 size)
            {
                var thing = new GameObject(name);
                thing.transform.SetParent(it.transform, false);
                thing.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0));
                Instantiate(Kit.I.Prop(name), thing.transform);
                var solid = new GameObject("Metal") { layer = World.Layer }.AddComponent<BoxCollider>();
                solid.transform.SetParent(thing.transform, false);
                (solid.center, solid.size) = (Vector3.up * size.y / 2, size);
                var way = thing.AddComponent<NavMeshObstacle>();
                (way.carving, way.center, way.size) = (true, solid.center, size);
                thing.SetActive(it.Out);
                it.late.Add(thing);
            }
            foreach (var (at, yaw) in Heights.Blocks) Put("Barricade", at, yaw, new(160, 52, 16));
            Put("PoliceVan", Heights.Van.at, Heights.Van.yaw, new(80, 92, 190));
            if (it.Out) Game.Dress(Heights.Curfew);
            else for (var i = Heights.Squads.from; i < Heights.Squads.to; i++) game.Crowd[i].Sleep();
            it.Set();
            return it;
        }

        Collider shut;
        Quaternion hang;

        void Set()
        {
            door.rotation = Quaternion.Euler(0, Heights.Nicks.yaw + 100 * Mathf.SmoothStep(0, 1, open), 0) * hang;
            shut.enabled = open < 0.4f;
            foreach (var leaf in leaves)
            {
                leaf.slab.position = leaf.plan.at + Vector3.down * ((leaf.plan.high + 2) * (1 - Mathf.SmoothStep(0, 1, leaf.share)));
                leaf.slab.gameObject.SetActive(leaf.share > 0);
                leaf.way.enabled = leaf.share == 1;
            }
        }

        public void Tick(float dt)
        {
            var game = Game.I;
            var at = game.Player.State.position;
            Read(game, dt);
            since += dt;
            var local = Quaternion.Euler(0, -Heights.Nicks.yaw, 0) * (at - Heights.Nicks.at);
            var inside = Mathf.Abs(local.x) < 236 && local.z is > -166 and < 126;
            if (part < Part.Out)
            {
                nick.Hold();
                if (OnClose(at)) wandered += dt;
                if (!nick.Alive) Lockdown(line <= System.Array.IndexOf(Lines, Ship));
            }
            switch (part)
            {
                case Part.Looking when inside:
                    Talk();
                    break;
                case Part.Looking when Mathf.Abs(local.x) < 60 && local.z is > 120 and < 200:
                    (part, since) = (Part.Knocking, 0);
                    for (var k = 0; k < 3; k++) StartCoroutine(Rap(0.22f * k));
                    break;
                case Part.Knocking:
                    if (since - dt < 0.8f && since >= 0.8f) Hunter.Shout("WHO IS IT?", true);
                    if (since > Knock) open = Mathf.MoveTowards(open, 1, dt * 1.6f);
                    if (since - dt < Knock && since >= Knock) Sfx.At("Groan", door.position, 0.5f);
                    if (open == 1 || inside) Talk();
                    break;
                case Part.Talking:
                    open = Mathf.MoveTowards(open, 1, dt * 1.6f);
                    if (line < Lines.Length && since >= Line * line) Hunter.Shout(Lines[line++], true);
                    else if (since >= Line * Lines.Length) Lockdown(false);
                    break;
                case Part.Out:
                    if (called < Calls.Length && since >= Calls[called].when)
                    {
                        Sfx.Play("Tannoy");
                        Hunter.Shout(Calls[called++].words, true);
                    }
                    break;
            }
            foreach (var leaf in leaves)
            {
                var want = (leaf.plan.opens ? !Out && !Cheats.Free : Out) ? 1 : 0;
                // Not through you.
                if (leaf.share == want || (want == 1 && Movement.Flat(at - leaf.plan.at).magnitude < leaf.plan.wide)) continue;
                if (leaf.share is 0 or 1) Sfx.At("Groan", leaf.plan.at + Vector3.up * 50);
                leaf.share = Mathf.MoveTowards(leaf.share, want, dt / Takes);
            }
            Set();
        }

        System.Collections.IEnumerator Rap(float after)
        {
            yield return new WaitForSeconds(after);
            Sfx.At("Thud", door.position + Vector3.up * 50);
        }

        void Talk() => (part, since, line) = (Part.Talking, 0, 0);

        /// Everybody knows where you are now. `early`: he never got round to the part about the ship.
        void Lockdown(bool early)
        {
            var game = Game.I;
            (part, since, called, open) = (Part.Out, 0, 0, 1);
            ToldAt = game.Clock;
            if (early) ticket = 6;
            game.Taken.Add(Heights.Nicks.at);
            foreach (var thing in late) thing.SetActive(true);
            for (var i = Heights.Squads.from; i < Heights.Squads.to; i++) game.Crowd[i].Rouse(false);
            Game.Dress(Heights.Curfew);
            game.Save(Heights.Nicks.Of(-100, 13, 40));
        }

        /// Stood in front of it and looking at it: that's reading.
        void Read(Game game, float dt)
        {
            Reading = (ticket -= dt) > 0 ? Case : null;
            if (Reading != null) return;
            var eye = game.Player.Eye;
            var best = Squarely;
            foreach (var clue in Heights.Clues)
            {
                var to = clue.at - eye.position;
                if (to.magnitude > Near || Vector3.Angle(eye.forward, to) is var off && off > best) continue;
                (Reading, best) = (clue, off);
            }
            if (Reading == null || Known(Reading)) return;
            game.Taken.Add(Reading.at);
            if (Reading.tells == null) return;
            ToldAt = game.Clock;
            Sfx.Play("Chime");
        }

        /// For looking at it from there on: 0 knowing everything, 1 in the lockdown.
        public void Skip(int to)
        {
            for (var i = 0; i < Heights.Telling; i++) Game.I.Taken.Add(Heights.Clues[i].at);
            if (to > 0 && !Out) Lockdown(false);
        }
    }
}
