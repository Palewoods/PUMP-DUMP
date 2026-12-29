using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// A human with a rifle, out to put the zombie down. They move with the player's own movement code,
    /// slowed down and without the tricks. Once one sees you it closes in, keeps its distance and
    /// strafes, and fires slow glowing slugs; its muzzle glows brighter just before each. From
    /// then on it knows where you are, and comes round whatever's in the way: see Routes.
    public class Hunter : Target
    {
        public const float Full = 120;
        /// What a medic's needle is full of.
        public static readonly Color Dart = new(0.35f, 1, 0.45f);
        /// Neighbours, and the staff who only take the minutes.
        const float Soft = 70, RespawnTime = 10;
        const float SightRange = 3500, KeepAway = 900, TooClose = 350;
        const float AttackCooldown = 1.8f, Windup = 0.55f, StrafeTime = 1.6f, StrafeSpeed = 0.55f;
        /// How much they lead a moving target: 0 where you are, 1 where you'll be.
        const float Lead = 0.5f;
        /// One shot this hard, or any blast that kills, and they come apart.
        const float GibDamage = 110;
        static readonly Vector3 Eye = new(0, 64, 0);
        /// Butcher, soldier, docker, fisherman: where his gun ends (the MUZZLE line blender/characters.py prints), and how he stands.
        static readonly (Vector3 muzzle, float crouch, float spread)[] Builds =
        {
            (new(5.9f, 46.2f, 26), 0.5f, 6), (new(0.5f, 56, 42), 1.25f, 0), (new(0.5f, 58, 41), 0.85f, 2), (new(0.5f, 55, 42), 0.8f, 0),
            // Dressing gown, cook, nightdress; the association.
            (new(0.5f, 56, 38), 0.35f, 3), (new(3.5f, 47, 36), 0.4f, 5), (new(-0.2f, 53.4f, 43.2f), 0.7f, 1), (new(0.5f, 56, 42), 0.9f, 2),
            // Head office, in robes: one with a knife, one with a clipboard. No guns: it was a nice evening out.
            (new(0, 48, 16), 0.8f, 2), (new(0, 48, 16), 0.4f, 4),
            // The ship's crew: a sailor with a carbine, a deckhand with a pump gun.
            (new(1.9f, 59.6f, 42), 1, 1), (new(2, 47.6f, 36), 0.6f, 4),
            // The ship's doctor, with a syringe.
            (new(1.2f, 48, 40.8f), 0.75f, 2),
        };

        /// Neighbours: they notice you this close, walk out of the front door, stare, and only then start shooting,
        /// from close up, with bird shot.
        const float NoticeRange = 1900, WalkOut = 1.1f, Stare = 2.3f, Pellets = 5, PelletDamage = 5, PelletLife = 0.8f;
        const int Docker = 2, Fisherman = 3, FirstNeighbour = 4, Association = 7, Knifer = 8, Clerk = 9, Sailor = 10, Deckhand = 11, Medic = 12;
        /// The staff: how long they gape at you first, how far they see by candlelight, and how the knife is used.
        const float Gape = 1.1f, Candlelight = 1500, StabFrom = 80, StabReach = 105, StabWindup = 0.38f, StabAgain = 0.9f, StabDamage = 20, StabTurn = 0.7f;
        /// When the next of them may have a go. All at once is over in five seconds.
        static float turn;
        /// A dart does little harm by itself: see Operate.
        const float DartDamage = 8;

        static readonly string[] Neighbourly =
        {
            "HAROLD? THERE'S A MAN ON THE LAWN", "IS HE... IS HE DEAD?", "THE BURGERS AREN'T EVEN DONE YET", "SIR, THIS IS A PRIVATE ROAD", "WE ALREADY GAVE TO CHARITY",
            "I SAID WE NEEDED A GATE. DIDN'T I SAY?", "NOT ON MY GRASS", "MY MOTHER IS TRYING TO SLEEP", "IS THIS ABOUT THE HEDGE?", "LINDA, FETCH THE GOOD SHELLS",
        };
        static readonly string[] Official = { "HOMEOWNERS ASSOCIATION. YOU ARE IN BREACH OF BYLAW NINE", "SECOND SQUAD, PROTECT THE HYDRANGEAS", "TAKE IT UP WITH TOM MORROW" };

        static readonly string[] Shift = { "THIS ONE'S OUT OF HIS PACKAGING", "DID ANYBODY SIGN FOR HIM?", "THAT'S A RETURN", "I'M NOT LIFTING THAT", "HE'S NOT ON THE MANIFEST", "I'M OFF AT SIX", "MIND THE PARCELS" };
        static readonly string[] Loyal = { "LIE BACK DOWN, SIR", "WE HAD A REHEARSAL AND EVERYTHING", "FOR THE COMPANY!", "I'VE NEVER DONE THIS BIT BEFORE", "HR SAID THIS WAS SYMBOLIC" };
        static readonly string[] Afloat = { "MAN OVERBOARD! WRONG WAY!", "WHO LET THE CARGO OUT?", "HE'S NOT TIED DOWN", "STOWAWAY!", "GET BACK IN YOUR BOX", "I GET SEASICK, DON'T MAKE ME RUN", "THE CAPTAIN LEFT IN THE GOOD BOAT", "THIS IS NOT A PASSENGER SHIP" };
        static readonly string[] Medical = { "YOU'RE DUE A PROCEDURE", "THIS WON'T HURT ME A BIT", "THAT HEART RATE IS A LIABILITY", "HAVE YOU EATEN TODAY? WHOM?", "SAY AH" };
        static readonly string[] Sorry = { "I'M ONLY IN ACCOUNTS", "I CAME FOR THE COFFEE", "THIS ISN'T IN THE HANDBOOK", "I HAVE HOLIDAY BOOKED", "I VOTED FOR THE BOWLING" };

        /// The last thing anybody shouted, and when, for the HUD.
        public static string said;
        public static float saidAt;

        static MovementTuning tuning;

        Actor body;
        Vector3 muzzleAt;
        Material muzzleGlow;
        Light warning;
        MovementState state;
        Vector3 previous, post;
        /// The way to you, which corner of it comes next, and how long until it's worked out again.
        NavMeshPath path;
        Vector3[] corners;
        int corner;
        float replan;
        float yaw, startYaw, health, cooldown, strafe, strafeTimer, stuck, flash, quirk;
        float windup = -1, deadFor = -1;
        /// Since a neighbour noticed you, or -1.
        float noticed = -1;
        int number, look;
        bool alerted, respawns;
        float criedAt = -9, walked;
        /// After you.
        public bool Angry => alerted && Alive;

        /// Runs away, and needn't be dealt with.
        public bool Harmless => look == Clerk;
        bool Staff => look is Knifer or Clerk;
        /// Bird shot, from close up.
        bool Pelting => Neighbour || look == Deckhand;
        /// Has had a needle in you, and your heart won't be right until they're dead.
        public bool Operated { get; private set; }
        bool Neighbour => look is >= FirstNeighbour and < Association;

        public override bool Alive => deadFor < 0;
        public override Vector3 Feet => state.position;

        /// The level's `index`th hunter, looking like the kit's `look`th.
        public static Hunter Spawn(Vector3 post, int index, int look, bool respawns)
        {
            var go = new GameObject("Hunter " + index);
            go.transform.position = post;
            var hunter = go.AddComponent<Hunter>();
            // It doesn't turn with them, so it's as deep as it's wide; and a bit wider than they are, elbows and all.
            hunter.half = new Vector3(21, 38, 21);
            hunter.body = Instantiate(Kit.I.hunters[look], go.transform).AddComponent<Actor>();
            (hunter.muzzleAt, hunter.body.crouch, hunter.body.spread) = Builds[look];
            (hunter.number, hunter.look) = (index, look);
            hunter.muzzleGlow = hunter.body.Look("glow_muzzle");
            if (hunter.Staff) hunter.muzzleGlow.SetColor("_EmissionColor", new Color(4.5f, 5, 4));
            hunter.warning = new GameObject("Warning").AddComponent<Light>();
            hunter.warning.transform.SetParent(go.transform, false);
            hunter.warning.transform.localPosition = hunter.muzzleAt + Vector3.forward * 6;
            hunter.warning.color = look == Medic ? Dart : new Color(1, 0.45f, 0.12f);
            hunter.warning.range = 260;
            hunter.post = post;
            // Neighbours look out over the road, everyone else back the way you come.
            var altar = Movement.Flat(Levels.Altar - post);
            hunter.startYaw = hunter.Staff && altar.magnitude < 450 ? Mathf.Atan2(altar.x, altar.z) : !hunter.Neighbour ? Mathf.PI : post.x < 0 ? Mathf.PI / 2 : -Mathf.PI / 2;
            hunter.quirk = index * 0.618034f % 1;
            hunter.strafe = index % 2 == 0 ? 1 : -1;
            hunter.respawns = respawns;
            hunter.path = new NavMeshPath();
            hunter.Stand();
            return hunter;
        }

        void Stand()
        {
            state = MovementState.At(post);
            previous = post;
            corners = null;
            replan = 0;
            yaw = startYaw;
            health = Neighbour || Harmless ? Soft : Full;
            noticed = -1;
            deadFor = windup = -1;
            alerted = Operated = false;
            cooldown = AttackCooldown * (0.5f + quirk);
            strafeTimer = StrafeTime * quirk;
            body.dead = -1;
            body.gameObject.SetActive(true);
        }

        static MovementTuning Slowed()
        {
            if (tuning) return tuning;
            tuning = Instantiate(Kit.I.movement);
            tuning.walkSpeed = tuning.sprintSpeed = 280;
            tuning.groundAccel = tuning.groundFriction = 2500;
            tuning.jumpHeight = 60;
            tuning.airJumps = 0;
            tuning.dashCharges = 0;
            tuning.wallRunMinSpeed = float.PositiveInfinity;
            tuning.wallJumps = 0;
            tuning.maxSpeed = 1200;
            return tuning;
        }

        public override void Damage(float amount, Vector3 direction, Wound wound)
        {
            if (!Alive) return;
            health -= amount;
            flash = 1;
            body.flinch = Mathf.Min(body.flinch + amount / 60, 1);
            alerted = true; // shooting one from behind still gets its attention
            noticed = Mathf.Max(noticed, Stare);
            Fx.I.Blood(Middle + Vector3.up * 8, direction, wound == Wound.Shot ? 9 : 26);
            if (health > 0)
            {
                if (Game.I.Clock - criedAt > 0.5f) Sfx.At("Pain", Middle, 0.9f);
                criedAt = Game.I.Clock;
                return;
            }
            deadFor = 0;
            windup = -1;
            if (wound == Wound.Blast || (wound == Wound.Shot && amount >= GibDamage))
            {
                body.gameObject.SetActive(false);
                Fx.I.Gib(Feet, Movement.Flat(direction).normalized);
            }
            else
            {
                body.dead = 0;
                // Falls away from the shot.
                var away = Movement.Flat(direction);
                if (away.sqrMagnitude > 0.01f) yaw = Mathf.Atan2(-away.x, -away.z);
                Fx.I.Blood(Middle, direction, 34);
                Sfx.At("Splat", Middle, 0.6f);
                Sfx.At("Death", Middle);
            }
            Game.I.HunterDied();
        }

        public void Tick(float dt)
        {
            var player = Game.I.Player;
            if (!Alive)
            {
                deadFor += dt;
                body.dead = body.dead < 0 ? -1 : deadFor;
                // The body still falls to the ground.
                previous = state.position;
                state = Movement.Step(state, new MoveInput(), Slowed(), dt);
                if (respawns && deadFor >= RespawnTime) Stand();
                return;
            }

            var eye = state.position + Eye;
            var toPlayer = player.EyePosition - eye;
            var distance = toPlayer.magnitude;
            // The suburbs mind their own business until you're outside their house, or at their checkpoint.
            var sees = distance < (look == Association && !alerted ? NoticeRange : Staff && !alerted ? Candlelight : SightRange) && World.Clear(eye, player.EyePosition);
            if (Neighbour && noticed < Stare)
            {
                sees = false;
                if (noticed < 0 && distance > NoticeRange) { }
                else if ((noticed = Mathf.Max(noticed, 0) + dt) >= Stare) alerted = true;
            }
            if (sees)
            {
                if (!alerted && look == Association) Shout(Official[number % Official.Length]);
                if (!alerted && look is Docker or Fisherman) Shout(Shift[number % Shift.Length]);
                if (!alerted && look is Sailor or Deckhand) Shout(Afloat[number % Afloat.Length]);
                if (!alerted && look == Medic) Shout(Medical[number % Medical.Length]);
                if (!alerted && Staff) Shout((Harmless ? Sorry : Loyal)[number / 2 % Sorry.Length]);
                alerted = true;
            }

            var wish = Vector2.zero;
            if (Neighbour && noticed >= 0 && !alerted)
            {
                if (noticed < WalkOut) wish = Vector2.up;
                else
                {
                    if (noticed - dt < WalkOut) Shout(Neighbourly[number % Neighbourly.Length]);
                    yaw = Mathf.Atan2(toPlayer.x, toPlayer.z);
                }
            }
            if (alerted)
            {
                var to = Movement.Flat(player.State.position - state.position);
                var way = Vector3.zero;
                var retreat = false;
                if (Staff)
                {
                    noticed = Mathf.Max(noticed, 0) + dt;
                    if (noticed > Gape * (0.4f + quirk) && windup < 0)
                    {
                        if (!Harmless) way = to.magnitude > 58 ? Towards(player.State.position, dt) : way;
                        else if (retreat = to.magnitude < 1300) way = Away(to);
                    }
                }
                else if (!sees || distance > (Pelting || look == Medic ? KeepAway / 2 : KeepAway)) way = to.magnitude > 60 ? Towards(player.State.position, dt) : way;
                else
                {
                    strafeTimer -= dt;
                    var side = Vector3.Cross(Vector3.up, to).normalized;
                    way = distance < TooClose ? -to.normalized : side * strafe;
                    var blocked = !Routes.Open(state.position, way * 60);
                    if (blocked) way = side * strafe;
                    if (strafeTimer <= 0 || (blocked && !Routes.Open(state.position, way * 60)))
                    {
                        strafe = -strafe;
                        strafeTimer = StrafeTime * (0.7f + 0.6f * quirk);
                        way = side * strafe;
                        if (!Routes.Open(state.position, way * 60)) way = Vector3.zero;
                    }
                    // Slower than they run, and not at all while taking aim: that's when to hit them.
                    way *= windup >= 0 ? 0 : StrafeSpeed;
                }
                // Eyes on you, or on where they're going.
                var face = (sees && !retreat) || way == Vector3.zero ? to : way;
                if (face.magnitude > 0.1f) yaw = Mathf.Atan2(face.x, face.z);
                var ahead = Movement.Facing(yaw);
                wish = new Vector2(Vector3.Dot(way, Vector3.Cross(Vector3.up, ahead)), Vector3.Dot(way, ahead));
            }

            // Pushing but not getting anywhere: hop, and think again.
            var jump = false;
            if (wish != Vector2.zero && state.onGround && Movement.Flat(state.velocity).magnitude < 40)
            {
                stuck += dt;
                if (stuck > 0.4f)
                {
                    jump = true;
                    stuck = replan = 0;
                }
            }
            else stuck = 0;

            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = wish, yaw = yaw, jump = jump }, Slowed(), dt);
            walked = state.onGround ? walked + Actor.Cadence(Movement.Flat(state.velocity).magnitude) * dt : walked;
            if (walked > 1)
            {
                walked = 0;
                if (distance < 1200) Sfx.At("Step", state.position, 0.8f, 0.12f);
            }
            if (state.position.y < -2000)
            {
                state = MovementState.At(post);
                previous = post;
            }

            if (Staff)
            {
                if (!Harmless) Stab(dt, player, sees ? distance : 9999);
                return;
            }
            if (windup >= 0)
            {
                windup += dt;
                if (windup < Windup) return;
                windup = -1;
                cooldown = AttackCooldown * (0.8f + 0.4f * quirk);
                if (sees) Fire(player);
            }
            else if (sees)
            {
                cooldown -= dt;
                if (cooldown <= 0) windup = 0;
            }
        }

        /// Which way to walk to get there: round things, and as near as there's a way.
        Vector3 Towards(Vector3 goal, float dt)
        {
            replan -= dt;
            if (replan <= 0 && state.onGround)
            {
                replan = 0.5f + 0.3f * quirk;
                corners = Routes.Find(state.position, goal, path) ? path.corners : null;
                corner = 1;
            }
            if (corners == null || corners.Length < 2) return Movement.Flat(goal - state.position).normalized;
            while (corner < corners.Length - 1 && Movement.Flat(corners[corner] - state.position).magnitude < 20) corner++;
            var to = Movement.Flat(corners[corner] - state.position);
            return to.magnitude < 20 ? Vector3.zero : to.normalized;
        }

        /// Which way to run from something: straight away, or as near as there's room to.
        Vector3 Away(Vector3 from)
        {
            foreach (var turn in new[] { 0, 45, -45, 90, -90, 135 })
            {
                var way = Quaternion.Euler(0, turn * strafe + 28 * (quirk - 0.5f), 0) * -from.normalized;
                if (Routes.Open(state.position, way * 140)) return way;
            }
            return Vector3.zero;
        }

        /// Back goes the arm, a moment to get out of the way, and in.
        void Stab(float dt, Player player, float distance)
        {
            cooldown -= dt;
            if (windup < 0)
            {
                if (distance < StabFrom && cooldown <= 0 && noticed > Gape && Time.time >= turn)
                {
                    windup = 0;
                    turn = Time.time + StabTurn;
                }
                return;
            }
            windup += dt;
            if (windup < StabWindup) return;
            windup = -1;
            cooldown = StabAgain * (0.8f + 0.5f * quirk);
            body.kick = -1.6f; // the whole of them goes with it
            Sfx.At("Swish", Middle);
            if (distance < StabReach && player.State.dash == null) Game.I.HurtPlayer(StabDamage, "STABBED, AGAIN");
        }

        /// At the ceremony: they stand where they were put, until the sacrifice sits up. Then they'd like a little more room.
        public void Attend(float dt, bool away)
        {
            noticed = away ? Mathf.Max(noticed, 0) + dt : -1;
            var back = away && Staff && noticed is > 0.5f and < 1.3f && Movement.Flat(Levels.Altar - state.position).magnitude < 200;
            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = back ? Vector2.down * 0.4f : Vector2.zero, yaw = yaw }, Slowed(), dt);
        }

        /// Thrown off their feet, and off their aim.
        public void Stagger(Vector3 push)
        {
            if (!Alive) return;
            state.velocity += push;
            windup = -1;
            cooldown = Mathf.Max(cooldown, 0.9f);
            body.flinch = 1;
        }

        /// One voice at a time, or nobody could read it. `over`: except this one.
        public static void Shout(string words, bool over = false)
        {
            if (!over && said != null && Game.I.Clock - saidAt < 1.6f) return;
            (said, saidAt) = (words, Game.I.Clock);
        }

        /// The procedure: something's left clamped round your heart, and it can't fill as far.
        public void Operate()
        {
            if (!Alive || Operated) return;
            Operated = true;
            Game.I.Tend();
            Sfx.Play("Squelch");
        }

        void Fire(Player player)
        {
            var muzzle = state.position + Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0) * muzzleAt;
            var chest = player.State.position + Vector3.up * 36;
            var aim = chest + player.State.velocity * (Vector3.Distance(muzzle, chest) / Slug.Speed * Lead);
            var way = (aim - muzzle).normalized;
            if (look == Medic)
            {
                Slug.Fire(muzzle, way, DartDamage, 4, this);
                body.kick = 0.4f;
                Sfx.At("Swish", muzzle);
                return;
            }
            if (!Pelting) Slug.Fire(muzzle, way);
            else
                for (var i = 0; i < Pellets; i++) Slug.Fire(muzzle, (way + Random.insideUnitSphere * 0.09f).normalized, PelletDamage, PelletLife);
            body.kick = 1;
            Fx.I.Flash(muzzle, new Color(1, 0.6f, 0.25f), 420, 0.08f, 1.6f);
            Fx.I.Smoke(muzzle, 12);
            Sfx.At(Pelting ? "Shotgun" : "Rifle", muzzle);
        }

        void Update()
        {
            var dt = Time.deltaTime;
            transform.position = Vector3.Lerp(previous, state.position, Game.Blend);
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0), 1 - Mathf.Exp(-14 * dt));
            body.speed = Alive ? Movement.Flat(state.velocity).magnitude : 0;
            body.grounded = state.onGround || !Alive;
            var player = Game.I.Player;
            if (Neighbour && !alerted) body.aim = -40; // not sure about you yet
            else if (Staff) body.aim = Mathf.Lerp(body.aim, windup >= 0 ? 34 : Harmless || !alerted ? -6 : 4, 1 - Mathf.Exp(-16 * dt));
            else if (alerted && Alive)
            {
                var to = player.EyePosition - Vector3.up * 14 - (state.position + Eye);
                body.aim = Mathf.Lerp(body.aim, Mathf.Clamp(Mathf.Atan2(to.y, Movement.Flat(to).magnitude) * Mathf.Rad2Deg, -45, 50), 1 - Mathf.Exp(-10 * dt));
            }
            flash = Mathf.MoveTowards(flash, 0, dt * 12);
            body.kick = Mathf.MoveTowards(body.kick, 0, dt * 6);
            body.flinch = Mathf.MoveTowards(body.flinch, 0, dt * 4);
            var glow = windup >= 0 ? windup / Windup : 0;
            body.brace = Mathf.Lerp(body.brace, windup >= 0 ? 1 : 0, 1 - Mathf.Exp(-12 * dt));
            body.Flash(flash * 0.8f);
            body.Seen = Alive && !Harmless && Game.I.Hearing;
            if (Staff) return;
            muzzleGlow.SetColor("_EmissionColor", Color.Lerp(new Color(0.25f, 0.08f, 0.03f), look == Medic ? Dart * 9 : new Color(9, 4, 1.2f), glow * glow));
            warning.enabled = glow > 0;
            warning.intensity = Fx.Bright(0.5f * glow);
        }
    }

    /// A hunter's glowing slug: slow enough to dodge. Dash and it goes straight through you.
    public class Slug : MonoBehaviour
    {
        public const float Speed = 1300, Damage = 15, Radius = 7;

        float damage;
        Hunter surgeon;

        Vector3 velocity;
        float life;
        Material look;

        public static void Fire(Vector3 from, Vector3 direction, float damage = Damage, float life = 4, Hunter surgeon = null)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "Slug";
            Destroy(go.GetComponent<Collider>());
            var slug = go.AddComponent<Slug>();
            slug.velocity = direction * Speed;
            (slug.damage, slug.life, slug.surgeon) = (damage, life, surgeon);
            var r = go.GetComponent<Renderer>();
            r.material = Kit.I.slug;
            slug.look = r.material; // its own copy, where `a = b = c` would hand over the shared one
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            go.transform.position = from;
            go.transform.localScale = Vector3.one * Radius * 3;
            var light = go.AddComponent<Light>();
            if (surgeon) slug.look.SetColor("_BaseColor", Hunter.Dart);
            light.color = surgeon ? Hunter.Dart : new Color(1, 0.5f, 0.15f);
            light.range = 240;
            light.intensity = Fx.Bright(0.25f);
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            var player = Game.I.Player;
            var travel = velocity * dt;
            var from = transform.position;
            // The player's body as a line from just above the feet to just below the crown.
            var low = player.State.position + Vector3.up * 16;
            var high = low + Vector3.up * 40;
            for (var t = 0.5f; t <= 1; t += 0.5f)
            {
                var at = from + travel * t;
                var along = Mathf.Clamp01(Vector3.Dot(at - low, high - low) / (high - low).sqrMagnitude);
                if (Vector3.Distance(at, Vector3.Lerp(low, high, along)) >= 16 + Radius || player.State.dash != null) continue;
                if (surgeon) surgeon.Operate();
                Game.I.HurtPlayer(damage, surgeon ? "SURGICAL COMPLICATIONS" : "GUNSHOT");
                Destroy(gameObject);
                return;
            }
            life -= dt;
            if (World.CastRay(from, travel, out var hit)) Fx.I.Dust(hit.point, hit.normal);
            else if (life > 0)
            {
                transform.position += travel;
                return;
            }
            Destroy(gameObject);
        }

        void LateUpdate()
        {
            transform.rotation = Game.I.Player.Eye.rotation;
            look.mainTextureOffset = new Vector2((int)(life * 20) % 4 * 0.25f, 0); // four flickering pictures in a strip
        }

        void OnDestroy() => Destroy(look);
    }
}
