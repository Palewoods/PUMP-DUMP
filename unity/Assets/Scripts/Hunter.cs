using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// A human with a rifle, out to put the zombie down. They move with the player's own movement code,
    /// slowed down and without the tricks. They stand where they were put, looking one way, until they see you or hear a
    /// shot. Then each kind has its own way of going about it (see Ways): they walk, stop, and fire slow glowing slugs, the
    /// muzzle glowing brighter just before each. Lose them and they come to where they last saw you, and no further. Hit one
    /// of them with another's slug and they'll have that out first.
    public class Hunter : Target
    {
        public const float Full = 120;
        /// What a medic's needle is full of.
        public static readonly Color Dart = new(0.35f, 1, 0.45f);
        /// Neighbours, and the staff who only take the minutes.
        const float Soft = 70, RespawnTime = 10;
        /// How far they see once they're after you, and before; the cosine of how far round; and how near you're felt anyway.
        const float SightRange = 3500, Unaware = 2600, Askance = -0.1f, Felt = 200;
        /// How long it takes to believe it, how long they can guess where you went, and how long before they give up.
        const float Believe = 0.2f, Guess = 1.2f, GiveUp = 14;
        const float AttackCooldown = 1.8f, Windup = 0.55f;
        /// Bird shot's no use from further than this.
        const float PeltFrom = 1100;
        /// What being hit does when it hurts: this long stood there, and not again for a while.
        const float Winced = 0.4f, WinceAgain = 1.1f;
        /// How long they're cross with each other for, and what one's slug does to another.
        const float Feud = 7, Cross = 2;

        /// How each of them goes about it, by look: what they can take; how fast they walk; how near they like to get; how far
        /// they'll leave their post (0: as far as it takes); and how likely a solid hit is to stop them.
        static readonly (float health, float pace, float near, float leash, float wince)[] Ways =
        {
            // Butcher and docker walk straight at you; the soldier and the fisherman have found a good spot.
            (100, 0.9f, 260, 0, 0.5f), (90, 0.8f, 900, 400, 0.6f), (100, 0.85f, 280, 0, 0.5f), (80, 0.7f, 1500, 260, 0.8f),
            // The neighbours: two come off the porch and one doesn't. The association holds a line.
            (Soft, 0.7f, 240, 0, 0.8f), (Soft, 0.8f, 200, 0, 0.8f), (Soft, 0.6f, 500, 300, 0.9f), (110, 0.75f, 800, 700, 0.4f),
            (Full, 0.95f, 0, 0, 0.4f), (Soft, 0.95f, 0, 0, 1),
            // The sailor stays by something; the deckhand doesn't; the doctor makes house calls.
            (80, 0.8f, 1000, 450, 0.7f), (110, 0.85f, 220, 0, 0.45f), (90, 0.75f, 450, 0, 0.6f),
            (90, 0.85f, 550, 0, 0.6f), (Full, 0.55f, 420, 0, 0.3f), (Full, 0.95f, 0, 0, 0.35f), (Soft, 0.95f, 0, 0, 1), (Soft, 0.95f, 0, 0, 1),
            // The guard comes, the auditor sends slugs from his desk, and nothing much stops a manager.
            (90, 0.85f, 500, 0, 0.6f), (80, 0.8f, 1000, 500, 0.7f), (160, 0.6f, 300, 0, 0.15f),
        };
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
            // The company's police: one with a gun, one behind a shield. A ticket inspector, with an axe; and two people going home.
            (new(3.5f, 47.9f, 26.9f), 0.9f, 1), (new(8.8f, 49, 21.4f), 0.9f, 2), (new(-2.8f, 54.7f, 22.5f), 0.8f, 2), (new(0, 48, 16), 0.2f, 2), (new(0, 48, 16), 0.25f, 1),
            // Upstairs: the tower's own guard, an auditor, and middle management.
            (new(4.5f, 47.4f, 24), 0.9f, 2), (new(8.5f, 48.5f, 19.7f), 0.7f, 1), (new(1.9f, 60.3f, 40.4f), 0.6f, 1),
        };

        /// Neighbours: they notice you this close, walk out of the front door, stare, and only then start shooting,
        /// from close up, with bird shot.
        const float NoticeRange = 1900, WalkOut = 1.1f, Stare = 2.3f, Pellets = 5, PelletDamage = 5, PelletLife = 0.8f;
        const int Docker = 2, Fisherman = 3, FirstNeighbour = 4, Association = 7, Knifer = 8, Clerk = 9, Sailor = 10, Deckhand = 11, Medic = 12, Constable = 13, Riot = 14, Inspector = 15, FirstCommuter = 16, Guard = 18, Auditor = 19, Manager = 20;
        /// The staff: how long they gape at you first, how far they see by candlelight, and how the knife is used.
        const float Gape = 1.1f, Candlelight = 1500, StabFrom = 80, StabReach = 105, StabWindup = 0.38f, StabAgain = 0.9f, StabDamage = 20, StabTurn = 0.7f;
        /// When the next of them may have a go. All at once is over in five seconds.
        static float turn;
        /// A constable's gun: so many at a time, this far apart, each worth less than a rifle's.
        const int Burst = 3;
        const float BurstGap = 0.09f, BurstDamage = 6, PistolDamage = 9;
        /// The shield: it stops anything but a blast from as far round as this (the cosine), and turns this slowly (degrees a
        /// second). Run one down and it's no use to them for a while. They come this close, and stand there.
        /// What it takes before it breaks.
        public const float ShieldHealth = 200;
        const float ShieldWidth = 0.35f, ShieldTurn = 95, Bowled = 2.6f, BowlReach = 74, ShieldStop = 420;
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
        static readonly string[] Police = { "YOU'RE NOT INSURED TO BE HERE", "SIR, THIS IS A COMPANY STREET", "STOP, OR WE'LL INVOICE YOU", "PUT YOUR HEART WHERE I CAN SEE IT", "HE FITS THE DESCRIPTION. DEAD", "I'M ON DOUBLE TIME, TAKE YOURS" };
        static readonly string[] Fares = { "TICKETS, PLEASE", "THAT'S A PENALTY FARE", "THIS IS A FIRST CLASS CARRIAGE", "YOUR TICKET EXPIRED WHEN YOU DID", "FEET OFF THE SEATS" };
        static readonly string[] Passing = { "NOT AGAIN", "I'VE GOT A TRAIN", "DON'T LOOK AT HIM", "TAXI!", "IS HE SELLING SOMETHING?", "HE SMELLS LIKE THE OFFICE", "I DIDN'T SEE ANYTHING, SIR" };
        static readonly string[] Sorry = { "I'M ONLY IN ACCOUNTS", "I CAME FOR THE COFFEE", "THIS ISN'T IN THE HANDBOOK", "I HAVE HOLIDAY BOOKED", "I VOTED FOR THE BOWLING" };

        static readonly string[] Secure = { "SIR, YOU NEED A LANYARD", "NO HEARTS PAST THIS POINT", "HE HASN'T SIGNED IN", "I HAVE HIM ON CAMERA ONE. AND TWO. AND THERE HE IS", "THIS IS A SMOKE-FREE BUILDING", "VISITORS USE THE OTHER DOOR" };
        static readonly string[] Audited = { "YOU DON'T RECONCILE", "THAT'S GOING IN MY REPORT", "DO YOU HAVE A RECEIPT FOR THAT HEART?", "I'M WRITING YOU OFF", "ROUND HIM DOWN", "THIS IS NOT DEDUCTIBLE" };
        static readonly string[] Managed = { "LET'S TAKE THIS OFFLINE", "MY DOOR IS ALWAYS SHUT", "WHO APPROVED THIS?", "YOU'RE NOT A TEAM PLAYER", "I DON'T HAVE THE BANDWIDTH TO DIE", "LET'S CIRCLE BACK. YOU GO THAT WAY" };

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
        float yaw, startYaw, health, cooldown, strafe, stuck, flash, quirk;
        /// Where you were last seen, for how long you haven't been, and how long they've thought they saw something.
        Vector3 known;
        float lost, spotted;
        /// Sent for you: they always know.
        bool keen;
        /// Until they choose again how to walk, which way off straight (degrees), and whether that's nearer or only to the side.
        float stride, veer, aside, winced = -9;
        bool nearer;
        /// Another of them, who started it, and how much longer that matters more than you do.
        Hunter foe;
        float feud;
        /// Who they're shooting at: their eyes, and how they're moving.
        Vector3 mark, going;
        float windup = -1, deadFor = -1;
        /// Since a neighbour noticed you, or -1.
        float noticed = -1;
        int number, look;
        /// What they say when they see you.
        string[] shout;
        bool alerted, respawns;
        float criedAt = -9, walked;
        /// What's left of a burst and how long until the next of it; and how long they'll be without their shield.
        int burst;
        float burstIn, bowled, shield;
        /// Still has something to hide behind.
        bool Covered => shield > 0;
        /// After you, and not long since they saw you.
        public bool Angry => alerted && Alive && (keen || lost < 6);
        public bool Unwary => !alerted && Alive && !Dormant && !Harmless;

        /// Runs away, and needn't be dealt with.
        public bool Harmless => look is Clerk or (>= FirstCommuter and < Guard);
        /// Not here yet: neither seen nor shot at until they're woken.
        public bool Dormant { get; private set; }
        /// Left behind, for good. You needn't go back for them.
        public bool Gone { get; private set; }
        /// Nobody with a gun: they either come at you with something sharp or run.
        bool Staff => look is Knifer or Clerk or (>= Inspector and < Guard);
        /// Bird shot, from close up.
        bool Pelting => Neighbour || look == Deckhand;
        /// Has had a needle in you, and your heart won't be right until they're dead.
        public bool Operated { get; private set; }
        bool Neighbour => look is >= FirstNeighbour and < Association;
        /// For somebody in a room that's the same room as another, turned: where a place in yours is in theirs, and back again.
        public System.Func<Vector3, Vector3> here, there;
        Vector3 Here(Vector3 at) => here == null ? at : here(at);
        public Actor Body => body;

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
            if (hunter.Staff && hunter.muzzleGlow) hunter.muzzleGlow.SetColor("_EmissionColor", new Color(4.5f, 5, 4));
            hunter.warning = new GameObject("Warning").AddComponent<Light>();
            hunter.warning.transform.SetParent(go.transform, false);
            hunter.warning.transform.localPosition = hunter.muzzleAt + Vector3.forward * 6;
            hunter.warning.color = look == Medic ? Dart : new Color(1, 0.45f, 0.12f);
            hunter.warning.range = 260;
            hunter.post = post;
            // Neighbours look out over the road, everyone else back the way you come.
            var altar = Movement.Flat(Levels.Altar - post);
            var attending = hunter.Staff && altar.magnitude < 450;
            hunter.startYaw = attending ? Mathf.Atan2(altar.x, altar.z) : !hunter.Neighbour ? Mathf.PI : post.x < 0 ? Mathf.PI / 2 : -Mathf.PI / 2;
            hunter.quirk = index * 0.618034f % 1;
            // One in three's looking the other way, or off to the side. You may as well get something for walking quietly.
            if (!attending && !hunter.Neighbour && !hunter.Harmless && hunter.quirk < 0.34f) hunter.startYaw += hunter.quirk < 0.14f ? Mathf.PI : hunter.quirk < 0.24f ? Mathf.PI / 2 : -Mathf.PI / 2;
            hunter.strafe = index % 2 == 0 ? 1 : -1;
            hunter.respawns = respawns;
            hunter.path = new NavMeshPath();
            hunter.shout = look switch { Association => Official, Docker or Fisherman => Shift, Sailor or Deckhand => Afloat, Medic => Medical, Constable or Riot => Police, Inspector => Fares, Guard => Secure, Auditor => Audited, Manager => Managed, >= FirstCommuter => Passing, Clerk => Sorry, Knifer => Loyal, _ => null };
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
            health = Ways[look].health;
            shield = look == Riot ? ShieldHealth : 0;
            noticed = -1;
            deadFor = windup = -1;
            alerted = Operated = keen = false;
            lost = spotted = stride = 0;
            foe = null;
            cooldown = AttackCooldown * (0.5f + quirk);
            body.dead = -1;
            body.gameObject.SetActive(true);
        }

        static MovementTuning Slowed()
        {
            if (tuning) return tuning;
            tuning = Instantiate(Kit.I.movement);
            tuning.walkSpeed = tuning.sprintSpeed = 310;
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
            foe = null;
            lost = 0;
            known = Here(Game.I.Player.State.position);
            if (Shielded(direction, wound))
            {
                alerted = true;
                body.flinch = Mathf.Min(body.flinch + 0.15f, 1);
                Fx.I.Dust(Middle - Movement.Flat(direction).normalized * 24 + Random.insideUnitSphere * 9, -direction, true);
                Sfx.At("Clank", Middle, 0.6f);
                body.Hole(Mathf.Clamp(Mathf.RoundToInt(amount / 14), 1, 8));
                shield -= amount;
                if (!Covered) Uncover(direction);
                return;
            }
            health -= amount;
            if (Covered && wound == Wound.Blast) Uncover(direction);
            flash = wound == Wound.Blade ? Mathf.Clamp01(amount / 40) : 1; // a saw would never stop
            body.flinch = Mathf.Min(body.flinch + amount / 60, 1);
            alerted = true; // shooting one from behind still gets its attention
            noticed = Mathf.Max(noticed, Stare);
            if (wound != Wound.Burn) Fx.I.Blood(Middle + Vector3.up * 8, direction, wound == Wound.Shot ? 9 : 26);
            if (health > 0)
            {
                if (Game.I.Clock - criedAt > 0.5f) Sfx.At("Pain", Middle, 0.9f);
                criedAt = Game.I.Clock;
                if (wound != Wound.Burn && Game.I.Clock - winced > WinceAgain && Random.value < Ways[look].wince * Mathf.Min(amount / 30, 1))
                {
                    winced = Game.I.Clock;
                    Stop(Winced);
                }
                return;
            }
            deadFor = 0;
            windup = -1;
            burst = 0;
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

        /// That was the shield.
        void Uncover(Vector3 direction)
        {
            shield = 0;
            var way = Movement.Flat(direction).normalized;
            body.Disarm(way * 160 + Vector3.up * 330 + Random.insideUnitSphere * 90);
            Stagger(way * 220);
            for (var i = 0; i < 4; i++) Fx.I.Dust(Middle - way * 22 + Random.insideUnitSphere * 12, -way, true);
            Sfx.At("Clobber", Middle);
            Sfx.At("Clank", Middle);
            if (health > 0) Shout("THAT'S COMING OUT OF MY WAGES");
        }

        /// Whether the shield's between them and it. Nothing on legs stops a blast, or a fire.
        bool Shielded(Vector3 direction, Wound wound) =>
            Covered && wound is not (Wound.Blast or Wound.Burn) && bowled <= 0 && Blocks(Movement.Facing(yaw), direction);

        public static bool Blocks(Vector3 facing, Vector3 direction) => Vector3.Dot(facing, Movement.Flat(direction).normalized) < -ShieldWidth;

        /// Out of the way until they're wanted.
        public void Sleep()
        {
            Dormant = true;
            gameObject.SetActive(false);
        }

        /// On they come. `angry`: and they know where you are.
        public void Rouse(bool angry)
        {
            if (!Dormant || Gone) return;
            Dormant = false;
            gameObject.SetActive(true);
            alerted |= angry;
            keen = angry;
            noticed = angry ? Mathf.Max(noticed, Neighbour ? Stare : 0) : noticed;
        }

        /// Dead since before you woke up here.
        public void Bury()
        {
            deadFor = 99;
            Leave();
        }

        /// Nobody walks off a saw. Not with a shield in front of them, though.
        public void Hold()
        {
            if (Alive && !Covered) Stop(0.3f);
        }

        /// Where they stand, whatever they were doing.
        void Stop(float seconds)
        {
            held = seconds;
            state.velocity = Vector3.up * state.velocity.y;
            windup = -1;
            burst = 0;
            cooldown = Mathf.Max(cooldown, seconds);
        }

        /// Shot by one of their own. That can't be let go.
        public void Crossfire(float amount, Vector3 direction, Hunter by)
        {
            Damage(amount * Cross, direction, Wound.Shot);
            if (Alive && !Staff && by.Alive) (foe, feud) = (by, Feud);
        }

        public bool SameAs(Hunter other) => look == other.look;

        float held;

        /// Something loud, near enough to come and see about.
        public void Hear(Vector3 from)
        {
            if (!Unwary) return;
            (known, lost) = (Here(from), 0);
            if (Neighbour && noticed < Stare) noticed = Mathf.Max(noticed, 0);
            else alerted = true;
        }

        /// Whether somebody facing that way would see something over there.
        public static bool Notices(Vector3 facing, Vector3 to) => to.magnitude < Felt || Vector3.Dot(facing, Movement.Flat(to).normalized) > Askance;

        public void Leave()
        {
            Gone = Dormant = true;
            gameObject.SetActive(false);
        }

        public void Tick(float dt)
        {
            if (Dormant) return;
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

            bowled -= dt;
            held -= dt;
            if (Covered && bowled <= 0 && player.State.dash != null && Vector3.Distance(player.State.position, state.position) < BowlReach)
            {
                bowled = Bowled;
                Stagger(Movement.Flat(player.State.velocity).normalized * 420 + Vector3.up * 160);
                player.Shake(0.5f);
                Sfx.At("Clobber", Middle);
            }
            if (burst > 0 && (burstIn -= dt) <= 0)
            {
                burst--;
                burstIn = BurstGap;
                Shoot(player, BurstDamage, 0.035f);
            }

            var eye = state.position + Eye;
            if (foe && (!foe.Alive || (feud -= dt) <= 0)) foe = null;
            Vector3 eyes = foe ? foe.Feet + Eye : Here(player.EyePosition), feet = foe ? foe.Feet : Here(player.State.position);
            (mark, going) = (eyes, foe ? foe.state.velocity : player.State.velocity);
            var toPlayer = eyes - eye;
            var distance = toPlayer.magnitude;
            // The suburbs mind their own business until you're outside their house, or at their checkpoint.
            var sees = !Game.I.Unarmed && distance < (look == Association && !alerted ? NoticeRange : Staff && !alerted ? Candlelight : alerted ? SightRange : Unaware)
                && (alerted || (Neighbour && noticed >= 0) || Notices(Movement.Facing(yaw), toPlayer)) && World.Clear(eye, eyes);
            if (Neighbour && noticed < Stare)
            {
                sees = false;
                known = feet;
                if (noticed < 0 && distance > NoticeRange) { }
                else if ((noticed = Mathf.Max(noticed, 0) + dt) >= Stare) alerted = true;
            }
            spotted = sees ? spotted + dt : 0;
            sees &= alerted || spotted > Believe + 0.35f * quirk;
            lost = sees ? 0 : lost + dt;
            if (foe && lost > 1) foe = null;
            else if (!foe && (sees || keen || lost < Guess)) known = feet;
            else if (alerted && lost > GiveUp) alerted = false;
            if (sees)
            {
                if (!alerted && shout != null) Shout(shout[(Staff && look < Inspector ? number / 2 : number) % shout.Length]);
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
                var to = Movement.Flat(feet - state.position);
                var way = Vector3.zero;
                var retreat = false;
                if (Staff)
                {
                    noticed = Mathf.Max(noticed, 0) + dt;
                    if (noticed > Gape * (0.4f + quirk) && windup < 0)
                    {
                        if (!Harmless) way = to.magnitude > 58 ? Make(known, dt) : way;
                        else if (retreat = to.magnitude < 1300) way = Away(to);
                    }
                }
                else if (windup < 0 && burst == 0) way = March(feet, distance, sees, dt); // stood still to take aim: that's when to hit them
                way *= Ways[look].pace;
                if (held > 0) way = Vector3.zero;
                // Eyes on you, or on where they're going.
                var face = sees && !retreat ? to : way == Vector3.zero ? Movement.Flat(known - state.position) : way;
                if (face.magnitude > 0.1f)
                {
                    var turn = Mathf.Atan2(face.x, face.z);
                    yaw = Covered && sees ? bowled > 0 ? yaw : Mathf.MoveTowardsAngle(yaw * Mathf.Rad2Deg, turn * Mathf.Rad2Deg, ShieldTurn * dt) * Mathf.Deg2Rad : turn;
                }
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
                if (cooldown <= 0 && bowled <= 0 && held <= 0 && (!Pelting || distance < PeltFrom)) windup = 0;
            }
        }

        /// There, unless they're there.
        Vector3 Make(Vector3 goal, float dt) => Movement.Flat(goal - state.position).magnitude > 60 ? Towards(goal, dt) : Vector3.zero;

        /// A few steps at a time, never quite straight, and nearer until it's near enough. Nobody runs rings round you.
        Vector3 March(Vector3 feet, float distance, bool sees, float dt)
        {
            var (_, _, near, leash, _) = Ways[look];
            near *= 0.8f + 0.6f * quirk; // or they'd all stop on the same line
            var posted = leash > 0 && !keen;
            bool Within(Vector3 at) => !posted || Movement.Flat(at - post).magnitude < leash;
            if (!sees) return Make(Within(known) ? known : post, dt);
            if ((stride -= dt) <= 0)
            {
                stride = Random.Range(0.6f, 1.3f);
                nearer = distance > near && Within(state.position);
                veer = Random.Range(-32f, 32f);
                aside = Covered || Random.value < 0.45f ? 0 : Random.value < 0.5f ? 0.6f : -0.6f;
            }
            if (!nearer || distance < near)
            {
                var side = Vector3.Cross(Vector3.up, Movement.Flat(feet - state.position)).normalized * aside;
                return Routes.Open(state.position, side * 90) ? side : Vector3.zero;
            }
            var on = Towards(feet, dt);
            var off = Quaternion.Euler(0, veer, 0) * on;
            return Routes.Open(state.position, off * 90) ? off : on;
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
            if (distance < StabReach && player.State.dash == null) Game.I.HurtPlayer(StabDamage, look == Inspector ? "FARE DODGING" : "STABBED, AGAIN");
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
            if (look is Constable or Guard or Auditor)
            {
                (burst, burstIn) = (Burst, 0);
                return;
            }
            Shoot(player, look == Riot ? PistolDamage : Slug.Damage, 0);
        }

        void Shoot(Player player, float damage, float wild)
        {
            var muzzle = state.position + Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0) * muzzleAt;
            var low = foe ? foe.Feet : player.State.position;
            var chest = low + Vector3.up * 36;
            if (!foe) chest = Here(chest);
            var aim = low + Vector3.up * 36 + going * (Vector3.Distance(muzzle, chest) / Slug.Speed * Lead);
            if (!foe) aim = Here(aim);
            var way = ((aim - muzzle).normalized + Random.insideUnitSphere * wild).normalized;
            if (there != null) (way, muzzle) = (there(muzzle + way) - there(muzzle), there(muzzle));
            if (look == Medic)
            {
                Slug.Fire(muzzle, way, DartDamage, 4, this, this);
                body.kick = 0.4f;
                Sfx.At("Swish", muzzle);
                return;
            }
            if (!Pelting) Slug.Fire(muzzle, way, damage, 4, null, this);
            else
                for (var i = 0; i < Pellets; i++) Slug.Fire(muzzle, (way + Random.insideUnitSphere * 0.09f).normalized, PelletDamage, PelletLife, null, this);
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
                var to = mark - Vector3.up * 14 - (state.position + Eye);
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
        Hunter surgeon, shooter;

        Vector3 velocity;
        float life;
        Material look;

        public static void Fire(Vector3 from, Vector3 direction, float damage = Damage, float life = 4, Hunter surgeon = null, Hunter by = null)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = "Slug";
            Destroy(go.GetComponent<Collider>());
            var slug = go.AddComponent<Slug>();
            slug.velocity = direction * Speed;
            (slug.damage, slug.life, slug.surgeon, slug.shooter) = (damage, life, surgeon, by);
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
            if (Portal.Carry(ref from, ref velocity, dt))
            {
                transform.position = from;
                return;
            }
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
            // Somebody else in the way. Their own sort know better than to be.
            if (shooter)
            {
                Target.Meet(from, travel, out var struck);
                if (struck is Hunter other && other != shooter && !other.SameAs(shooter))
                {
                    other.Crossfire(damage, travel.normalized, shooter);
                    Destroy(gameObject);
                    return;
                }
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
