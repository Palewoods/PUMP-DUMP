using System.Collections.Generic;
using UnityEngine;
using static PumpDump.LevelBuilder;

namespace PumpDump
{
    /// The canteen, at night. You're shut in the manager's hatch until six, with two doors, so much electricity, and a band.
    public static partial class Levels
    {
        const float HatchFrom = -520, HatchTo = -800, DiningFrom = -816, DiningTo = -2100;

        static Floor Canteen => new()
        {
            name = "4  THE CANTEEN", words = "FOURTH FLOOR. THE CANTEEN IS SHUT. THE GOOD MORROWS PLAY EVERY NIGHT REGARDLESS. DO TIP THEM",
            along = 17000, end = DiningTo - Thick - Tower.Deep, kind = typeof(NightShift), build = BuildCanteen, music = "Foundry",
            stops = new[] { V(0, 1, HatchFrom + 80) },
            mood = Dim(new(0.018f, 0.02f, 0.03f), new(0.085f, 0.095f, 0.13f), new(1, 0.72f, 0.42f), 2.4f, 620),
        };

        static void BuildCanteen(LevelBuilder b)
        {
            var bone = new Color(0.7f, 0.64f, 0.5f);
            var red = new Color(0.55f, 0.06f, 0.05f);
            // Down the back stairs, as it were.
            b.Room(-120, 120, 0, 140, -Tower.Deep - Thick, HatchFrom + 16, Surface.Tiles, Surface.Tiles, Surface.Ceiling, new Way('n', 0), new Way('f', 0));
            b.Model("LiftFrame", V(0, 0, -Tower.Deep - Thick));
            b.Strip(V(0, 140, -250));
            b.Words("NIGHT MANAGER\nWANTED", V(-120, 90, -200), Vector3.right, 12, red);
            b.Words("NIGHT MANAGER WANTED\n(AGAIN)", V(120, 90, -330), Vector3.left, 9, red);
            b.Thing("Cooler", V(100, 0, -440), new(16, 58, 16), -90);

            // The hatch: a door each side of it, and a counter to look over.
            b.Room(-170, 170, 0, 140, HatchFrom, HatchTo, Surface.Tiles, Surface.Tiles, Surface.Ceiling, new Way('n', 0), new Way('w', -670), new Way('e', -670), new Way('f', 0, 240, 140));
            b.Box(V(-120, 0, HatchTo), V(120, 42, HatchTo - 16), Surface.Tiles, Surface.Plates);
            b.Box(V(-120, 104, HatchTo), V(120, 140, HatchTo - 16), Surface.Tiles, Surface.Plates, false);
            // Nobody's getting in that way, and you aren't getting out of it.
            for (var x = -96; x <= 96; x += 48) b.Trim(V(x - 1.6f, 42, HatchTo - 5), V(x + 1.6f, 104, HatchTo - 9), Surface.Plates, Surface.Plates);
            b.Solid(V(-120, 42, HatchTo - 2), V(-119, 104, HatchTo - 12), true);
            b.Thing("OfficeDesk", V(-120, 0, HatchFrom - 60), new(72, 32, 36), 180);
            b.Thing("OfficeChair", V(-60, 0, HatchFrom - 60), new(20, 24, 20), 100);
            b.Thing("Cabinet", V(140, 0, HatchFrom - 18), new(20, 54, 28), 180);
            b.Words("DOORS USE ELECTRICITY.\nSO DO YOU, IN A WAY", V(100, 116, HatchFrom), Vector3.forward, 7, red);
            b.Strip(V(0, 140, -640));

            // Two passages, round to the dining room.
            foreach (var s in new[] { -1, 1 })
            {
                b.Room(s < 0 ? -340 : 186, s < 0 ? -186 : 340, 0, 140, HatchFrom - 40, HatchTo, Surface.Tiles, Surface.Tiles, Surface.Ceiling, new Way(s < 0 ? 'e' : 'w', -670), new Way('f', s * 263, 110, 120));
                b.Light(V(s * 263, 120, -670));
                b.Thing("Cabinet", V(s * 322, 0, -600), new(20, 54, 28), -s * 90);
            }

            // Where people used to eat.
            b.Room(-620, 620, 0, 260, DiningFrom, DiningTo, Surface.Tiles, Surface.Veneer, Surface.Ceiling, new Way('n', -263, 110, 120), new Way('n', 263, 110, 120), new Way('n', 0, 240, 140), new Way('f', 0));
            foreach (var z in new[] { -1060, -1300, -1540 })
                foreach (var x in new[] { -400, 0, 400 })
                {
                    b.Thing("BoardTable", V(x, 0, z), new(260, 30, 90));
                    b.Thing("Bench", V(x, 0, z + 74), new(130, 26, 30), 180);
                }
            // A stage, and curtains.
            b.Box(V(-360, 0, -1800), V(-120, 40, DiningTo), Surface.Planks, Surface.Planks);
            b.Box(V(120, 0, -1800), V(360, 40, DiningTo), Surface.Planks, Surface.Planks);
            foreach (var s in new[] { -1, 1 }) for (var k = 0; k < 2; k++) b.Box(V(s * 180 + 60 * s, 0, -1800 + 32 * k + 32), V(s * 300, 24 - 12 * k + 4, -1800), Surface.Planks, Surface.Planks);
            b.Words("THE GOOD MORROWS", V(0, 212, DiningTo), Vector3.back, 34, red);
            b.Words("EVERY NIGHT. EVERY SINGLE NIGHT", V(0, 180, DiningTo), Vector3.back, 12, bone);
            foreach (var x in new[] { -240, 0, 240 }) b.Light(V(x, 210, -1880));
            b.Light(V(-460, 210, -1180));
            b.Light(V(460, 210, -1180));
            b.Model("LiftFrame", V(0, 0, DiningTo), 180);
            b.Words("TODAY'S SPECIAL:\nYESTERDAY'S", V(620, 120, -1250), Vector3.left, 16, bone);
            foreach (var s in new[] { -1, 1 }) b.Thing("OfficePlant", V(s * 590, 0, -850), new(24, 50, 24));
        }
    }

    public class NightShift : Storey
    {
        const float Hour = 13, Idle = 0.72f, Each = 1.25f;
        const int Hours = 6;

        /// One of the band.
        class Player_ : Target
        {
            public NightShift floor;
            public string says;
            /// Where it goes: from the stage to the door, and through it. `side` 0 left, 1 right.
            public Vector3[] way;
            public int side, node;
            public float wait, health = Tough, walk, flash, out_ = -1;
            public Transform look;
            public Material[] skins;
            Vector3 at;
            float yaw = 180;
            public const float Tough = 230;
            const float Pace = 175;

            public override bool Alive => floor && floor.Dark && out_ < 0;
            public override Vector3 Feet => at;
            public void Place(Vector3 where) => at = where;

            public override void Damage(float amount, Vector3 direction, Wound wound)
            {
                health -= amount * (wound == Wound.Blast ? 0.6f : 1);
                flash = 1;
                Fx.I.Dust(Middle - direction * 18 + Random.insideUnitSphere * 14, -direction, true);
                Sfx.At("Clank", Middle, 0.5f);
                if (health > 0) return;
                // It falls over, thinks about it, and is back at the start of the set.
                out_ = 0;
                Sfx.At("Clobber", Middle);
                for (var i = 0; i < 5; i++) Fx.I.Smoke(Middle + Random.insideUnitSphere * 20, 40);
            }

            public void Tick(float dt, float hurry)
            {
                flash = Mathf.MoveTowards(flash, 0, dt * 8);
                if (out_ >= 0)
                {
                    if ((out_ += dt) < 6 - hurry) return;
                    (out_, health, node, wait) = (-1, Tough, 0, 3);
                    at = way[0];
                    return;
                }
                var goal = way[node];
                var to = goal - at;
                if (to.magnitude > 3)
                {
                    var before = walk;
                    walk += dt * 2.1f;
                    if ((int)walk != (int)before) Sfx.At("Thud", at, 0.45f);
                    at += to.normalized * Mathf.Min(Pace * (1 + 0.12f * hurry) * dt, to.magnitude);
                    yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, dt * 260);
                    return;
                }
                if (node > 0) yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(You.State.position.x - at.x, You.State.position.z - at.z) * Mathf.Rad2Deg, dt * 200);
                if ((wait -= dt) > 0) return;
                if (node == way.Length - 2) // at the door
                {
                    if (floor.shutters[side].Shut)
                    {
                        // Knock knock. Then back to the tables.
                        Sfx.At("Clobber", at);
                        Sfx.At("Clank", at);
                        You.Shake(0.35f);
                        (node, wait) = (1, 3.4f - 0.3f * hurry);
                        floor.power -= 2;
                        return;
                    }
                    if (floor.shutters[side].open) (node, wait) = (node + 1, 0.05f);
                    return;
                }
                if (node == way.Length - 1)
                {
                    (node, wait) = (0, 5);
                    at = way[0];
                    Game.I.HurtPlayer(46, "TONIGHT'S SPECIAL GUEST");
                    You.Shake(1.6f);
                    Sfx.Play("Death", 1, 0.4f);
                    Hunter.Shout(says, true);
                    return;
                }
                node++;
                wait = Random.Range(1.6f, 4.2f) - 0.28f * hurry;
            }

            void LateUpdate()
            {
                var down = out_ >= 0 ? Mathf.SmoothStep(0, 1, out_ * 2.4f) * (1 - Mathf.SmoothStep(0, 1, out_ - 5)) : floor.Over ? 0.28f : 0;
                var step = (way[node] - at).magnitude > 3 ? Mathf.Sin(walk * Mathf.PI) : 0;
                transform.SetPositionAndRotation(at + Vector3.up * (3 * Mathf.Abs(step)), Quaternion.Euler(0, yaw, 0) * Quaternion.Euler(-80 * down, 0, 7 * step));
                // Never quite still, once the lights are out.
                if (floor.Dark && Random.value < 0.03f) look.localRotation = Quaternion.Euler(0, Random.Range(-9, 9), Random.Range(-4, 4));
                foreach (var skin in skins) if (!skin.name.Contains("glow_")) skin.SetColor("_EmissionColor", Color.white * (flash * 0.5f));
            }
        }

        /// A steel shutter, and the button for it.
        class Shutter : Target
        {
            public bool open = true;
            public float gap = 1;
            public NightShift floor;
            Transform leaf;
            Material lamp;
            float again;
            public Vector3 button;
            public bool Shut => gap <= 0.05f;
            public override bool Alive => floor && floor.Dark && floor.power > 0;
            public override Vector3 Feet => button - Vector3.up * half.y;
            public override void Damage(float amount, Vector3 direction, Wound wound) => Toggle();

            public void Toggle()
            {
                if (again > 0) return;
                again = 0.35f;
                open = !open;
                Sfx.At("Click", button);
                Sfx.At("Groan", button, 0.5f);
            }

            public static Shutter Put(NightShift floor, Vector3 at, Vector3 button, Vector3 normal)
            {
                var shutter = new GameObject("Shutter").AddComponent<Shutter>();
                shutter.transform.SetParent(floor.transform, false);
                (shutter.floor, shutter.button, shutter.half) = (floor, button, new(9, 11, 9));
                var leaf = GameObject.CreatePrimitive(PrimitiveType.Cube);
                (leaf.name, leaf.layer) = ("Metal", World.Layer);
                leaf.transform.SetParent(shutter.transform, false);
                leaf.transform.localScale = new(6, 114, 96);
                leaf.GetComponent<Renderer>().sharedMaterial = Kit.I.Picture("Corrugated");
                (shutter.leaf, leaf.transform.position) = (leaf.transform, at);
                shutter.home = at;
                var box = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(box.GetComponent<Collider>());
                box.transform.SetParent(shutter.transform, false);
                box.transform.position = button;
                box.transform.localScale = new(10, 14, 10);
                shutter.lamp = box.GetComponent<Renderer>().material = new Material(Kit.I.beacon);
                return shutter;
            }

            Vector3 home;

            public void Tick(float dt)
            {
                again -= dt;
                gap = Mathf.MoveTowards(gap, open ? 1 : 0, dt * 3.4f);
                leaf.position = home + Vector3.up * (112 * gap);
                lamp.SetColor("_BaseColor", floor.power <= 0 ? Color.black : open ? new Color(0.35f, 1.6f, 0.4f) : new Color(2, 0.2f, 0.12f));
            }
        }

        readonly List<Player_> band = new();
        readonly Shutter[] shutters = new Shutter[2];
        LiftDoors behind;
        float power = 100, clock = -1;
        bool over;
        Light[] lights;
        float[] bright;
        public bool Dark => clock >= 0 && !over;
        public bool Over => over;
        public override bool Done => over;

        public override void Prepare()
        {
            behind = LiftDoors.Put(transform, At(0, 0, -512));
            behind.open = true;
            for (var i = 0; i < 2; i++)
            {
                var s = i == 0 ? -1 : 1;
                shutters[i] = Shutter.Put(this, At(s * 178, 57, -670), At(s * 164, 62, -735), Vector3.right * -s);
            }
            var says = new[] { "GOOD EVENING, STAFF CANTEEN!", "THIS ONE'S FOR THE NIGHT MANAGER", "DO WE HAVE ANY BIRTHDAYS?" };
            var names = new[] { "Walrus", "Pelican", "Ox" };
            for (var i = 0; i < 3; i++)
            {
                var one = new GameObject(names[i]).AddComponent<Player_>();
                one.transform.SetParent(transform, false);
                one.half = new(30, 48, 30);
                (one.floor, one.says) = (this, says[i]);
                one.look = Instantiate(Kit.I.Prop(names[i]), one.transform).transform;
                one.skins = System.Array.ConvertAll(one.GetComponentsInChildren<Renderer>(), r => r.material);
                foreach (var skin in one.skins) skin.EnableKeyword("_EMISSION");
                Route(one, i, i == 1 ? 1 : i == 0 ? 0 : 1);
                one.wait = 5 + 7 * i;
                one.Place(one.way[0]);
                band.Add(one);
            }
            lights = GetComponentsInChildren<Light>();
            bright = System.Array.ConvertAll(lights, l => l.intensity);
        }

        void Route(Player_ one, int i, int side)
        {
            var s = side == 0 ? -1 : 1;
            one.side = side;
            one.way = new[]
            {
                At(i == 0 ? -280 : i == 1 ? 280 : 200, 40, -1960), At(s * 200, 0, -1660 + 30 * i), At(s * 200, 0, -1180), At(s * 263, 0, -900), At(s * 263, 0, -760), At(s * 232, 0, -670), At(s * 100, 0, -670),
            };
        }

        public override void Enter(Vector3 at) { }

        public override void Tick(float dt)
        {
            Prompt = null;
            behind.Tick(dt);
            foreach (var shutter in shutters) shutter.Tick(dt);
            var at = You.State.position;
            var z = at.z - plan.along;
            if (clock < 0)
            {
                if (z < 580) return;
                clock = 0;
                behind.open = false;
                Hunter.Shout("YOU'RE ON UNTIL SIX. IF ANYBODY KNOCKS, IT ISN'T ANYBODY", true);
                Sfx.Play("Thud");
                You.Shake(0.5f);
            }
            if (over) return;
            var hour = Mathf.FloorToInt(clock / Hour);
            clock += dt;
            if (clock >= Hour * Hours)
            {
                Morning();
                return;
            }
            if (Mathf.FloorToInt(clock / Hour) != hour)
            {
                Sfx.Play("Chime", 0.7f);
                // The ox isn't particular about which door.
                if (band[2].node == 0) Route(band[2], 2, Random.Range(0, 2));
            }
            if (power > 0)
            {
                power -= dt * (Idle + (shutters[0].open ? 0 : Each) + (shutters[1].open ? 0 : Each));
                if (power <= 0)
                {
                    power = 0;
                    foreach (var shutter in shutters) shutter.open = true;
                    Sfx.Play("Groan");
                    Hunter.Shout("THAT'S THE METER", true);
                }
            }
            // You can lean on them, too.
            foreach (var shutter in shutters)
            {
                shutter.half = new(9, 11, 9);
                if (GameInput.Pressed(Act.Melee) && Vector3.Distance(You.EyePosition, shutter.button) < 90) shutter.Toggle();
            }
            foreach (var one in band) one.Tick(dt, hour * 0.8f + (power <= 0 ? 3 : 0));
            for (var i = 0; i < lights.Length; i++)
                if (lights[i]) lights[i].intensity = power <= 0 ? bright[i] * 0.06f : bright[i] * (Mathf.PerlinNoise(Time.time * 9, i * 7.3f) > 0.27f ? 1 : 0.25f);
            Prompt = $"{(hour == 0 ? 12 : hour)} AM.  POWER {Mathf.CeilToInt(power)}%" + (hour == 0 ? ".  SHOOT THE BUTTONS TO SHUT THE DOORS" : "");
        }

        void Morning()
        {
            over = true;
            foreach (var shutter in shutters) shutter.open = true;
            for (var i = 0; i < lights.Length; i++) if (lights[i]) lights[i].intensity = bright[i] * 2.2f;
            RenderSettings.ambientSkyColor = RenderSettings.ambientEquatorColor = RenderSettings.ambientGroundColor = new(0.3f, 0.28f, 0.25f);
            Sfx.Play("Applause", 0.7f);
            Sfx.Play("Chime");
            Hunter.Shout("SIX O'CLOCK. YOU'VE BEEN A LOVELY AUDIENCE", true);
            Game.I.Health.Heal(Game.I.Health.max);
        }
    }
}
