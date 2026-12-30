using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// Where Tom Morrow sleeps, behind a bookcase in his office, and what he keeps by the bed.
    public class Bedroom : MonoBehaviour
    {
        /// How far along the office's wall the bookcase is, and the room behind it: its far wall and its two ends.
        public const float Door = -680, West = -1136, From = -540, To = -900, High = 170;
        const float Near = 190, Deep = 14;
        static Vector3 Stand => V(West + 14, 0, -734);
        /// Stood at the drawer.
        public static Vector3 Drawer => V(West + 52, 0, -734);

        public string Prompt { get; private set; }
        public bool Inside => Game.I.Player.State.position.x < -Levels.Suite;
        Transform shelf, drawer;
        Vector3 floor;
        /// How far each has got, and how long the drawer's been open.
        float gap, pulled, open;
        bool looked;

        public static void Build(LevelBuilder b, Color brass)
        {
            const float East = -Levels.Suite - Thick;
            b.Box(V(West - Thick, -Thick, From + Thick), V(East, 0, To - Thick), Surface.Carpet, Surface.Carpet, false);
            b.Box(V(West - Thick, High, From + Thick), V(East, High + Thick, To - Thick), Surface.Ceiling, Surface.Roof, false);
            b.Wall('n', West - Thick, East, From, 0, High, Surface.Veneer);
            b.Wall('f', West - Thick, East, To, 0, High, Surface.Veneer);
            b.Wall('w', To, From, West, 0, High, Surface.Veneer);
            b.Strip(V(-960, High, -720));
            b.Thing("MorrowBed", V(West + 54, 0, -804), new(88, 27, 108), 90);
            b.Solid(V(West, 0, -760), V(West + 8, 66, -848));
            b.Thing("Nightstand", Stand, new(32, 32, 26), 90);
            b.Model("PosterMan", V(West + 1, 112, -804), 90, 0.8f);
            b.Thing("OfficePlant", V(West + 26, 0, From - 28), new(24, 50, 24));
            // Three cabinets: one for the suits, one for the other suits, and one for people.
            for (var k = 0; k < 3; k++) b.Thing("Cabinet", V(-1000 + 52 * k, 0, From - 16), new(22, 54, 28));
            b.Words("SLEEP IS A LOAN", V(-950, 128, To), Vector3.back, 15, brass);
            b.Words("GOOD MORROW, TOM", V(East, 142, -800), Vector3.left, 13, brass);
        }

        public static Bedroom Put(Transform parent, Vector3 floor)
        {
            var room = new GameObject("Bedroom").AddComponent<Bedroom>();
            room.transform.SetParent(parent, false);
            room.floor = floor;
            var turn = Quaternion.Euler(0, 90, 0);
            room.shelf = new GameObject("Bookcase") { layer = World.Layer }.transform;
            var box = room.shelf.gameObject.AddComponent<BoxCollider>();
            (box.center, box.size) = (new(0, 59, -Deep / 2), new(120, 118, Deep));
            Instantiate(Kit.I.Prop("Bookcase"), room.shelf);
            room.drawer = new GameObject("Drawer").transform;
            Instantiate(Kit.I.Prop("NightDrawer"), room.drawer);
            foreach (var thing in new[] { room.shelf, room.drawer })
            {
                thing.SetParent(room.transform, false);
                thing.rotation = turn;
            }
            if (Found.kept)
            {
                // On its side, the right way up for whoever's looking in.
                var lies = new GameObject("Lies").transform;
                lies.SetParent(room.drawer, false);
                lies.localPosition = new(-0.5f, 21.4f, 2);
                lies.localRotation = Quaternion.LookRotation(Vector3.right, Vector3.back);
                Found.kept.Lay(lies);
            }
            room.Set();
            return room;
        }

        /// It goes back into the wall, then along behind it.
        void Set()
        {
            float back = Mathf.SmoothStep(0, 1, gap / 0.3f), along = Mathf.SmoothStep(0, 1, (gap - 0.25f) / 0.75f);
            shelf.position = floor + V(-Levels.Suite - (Thick + 4) * back, 0, Door - 122 * along);
            drawer.position = floor + Stand + Vector3.right * (15 * Mathf.SmoothStep(0, 1, pulled));
        }

        /// `welcome`: nobody's fighting, so it'll open for you. It never shuts you in.
        public void Tick(float dt, bool welcome)
        {
            var you = Game.I.Player;
            var at = you.State.position;
            var wide = Inside || (welcome && Movement.Flat(at - floor - V(-Levels.Suite, 0, Door)).magnitude < Near);
            if (gap != (wide ? 1 : 0))
            {
                if (gap is 0 or 1) Sfx.At("Groan", shelf.position, 0.6f);
                gap = Mathf.MoveTowards(gap, wide ? 1 : 0, dt * 1.1f);
                if (gap is 0 or 1) Sfx.At("Clank", shelf.position, 0.35f);
            }
            var beside = Inside && Movement.Flat(at - floor - Drawer).magnitude < 70;
            Prompt = beside && !looked ? "LOOK IN HIS DRAWER" : null;
            if (beside && !looked && Vector3.Angle(you.Eye.forward, drawer.position + new Vector3(12, 26, 0) - you.Eye.position) < 26)
            {
                looked = true;
                Sfx.Play("Drawer");
            }
            if (looked) pulled = Mathf.MoveTowards(pulled, 1, dt * 1.8f);
            if (pulled == 1) open += dt;
            // Long enough to see who's on the grip.
            if (open > 1.3f && Found.kept) Found.kept.shown = true;
            Set();
        }
    }
}
