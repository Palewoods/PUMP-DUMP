using UnityEngine;
using UnityEngine.AI;

namespace PumpDump
{
    /// A human with a rifle, out to put the zombie down. They move with the player's own movement code,
    /// slowed down and without the tricks. They stand where they were put, looking one way, until they see you or hear a
    /// shot. Then each kind has its own way of going about it (see Ways). Those with guns keep their distance and fire slow
    /// glowing slugs, the muzzle glowing brighter just before each; those without run at you, a few at a time, and jump. Lose them and they come to where they last saw you, and no further. Hit one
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

        /// The ones with something sharp run at you and jump the last of it. The ones with guns keep away and would rather you
        /// did. And a few do both: shoot for a while, lose patience, and come and hit you with the thing.
        public enum Kind { Rush, Shoot, Both }

        /// How each of them goes about it, by look: what they can take; how fast they go; which kind they are; how far off they like
        /// to be; how far they'll leave their post (0: as far as it takes); and how likely a solid hit is to stop them.
        static readonly (float health, float pace, Kind kind, float near, float leash, float wince)[] Ways =
        {
            // Butcher, soldier, docker, fisherman.
            (100, 0.8f, Kind.Shoot, 600, 600, 0.5f), (90, 0.8f, Kind.Shoot, 1100, 500, 0.6f), (100, 0.85f, Kind.Both, 650, 0, 0.45f), (80, 0.75f, Kind.Shoot, 1300, 350, 0.8f),
            // The neighbours: he keeps his lawn between you, the cook has a fork, and she stays on the porch. The association holds a line.
            (Soft, 0.75f, Kind.Shoot, 600, 500, 0.8f), (80, 1.15f, Kind.Rush, 0, 0, 0.5f), (Soft, 0.6f, Kind.Shoot, 700, 250, 0.9f), (110, 0.8f, Kind.Shoot, 850, 700, 0.4f),
            // Head office: one with a knife, and one who'd sooner throw something from over there.
            (Full, 1.3f, Kind.Rush, 0, 0, 0.4f), (Soft, 1.1f, Kind.Shoot, 700, 900, 1),
            (80, 0.8f, Kind.Shoot, 1100, 450, 0.7f), (110, 0.85f, Kind.Both, 600, 0, 0.4f), (90, 0.85f, Kind.Shoot, 600, 700, 0.6f),
            (90, 0.85f, Kind.Shoot, 750, 600, 0.6f), (Full, 0.55f, Kind.Shoot, 420, 0, 0.3f), (100, 1.3f, Kind.Rush, 0, 0, 0.35f), (Soft, 0.95f, Kind.Shoot, 0, 0, 1), (Soft, 0.95f, Kind.Shoot, 0, 0, 1),
            // The guard, the auditor at his desk, and a manager, who'll see you in person.
            (90, 0.85f, Kind.Shoot, 700, 900, 0.6f), (80, 0.8f, Kind.Shoot, 1100, 500, 0.7f), (160, 0.75f, Kind.Both, 700, 0, 0.15f),
            // A docker with a hook, and a stoker with his shovel; and Nick, who's only ever been good at leaving.
            (90, 1.2f, Kind.Rush, 0, 0, 0.45f), (100, 1.15f, Kind.Rush, 0, 0, 0.35f), (Soft, 1, Kind.Shoot, 0, 0, 1),
            // The hospital: a ward sister, a surgeon with his saw, a porter who'll shoot you or move you, the gas man, and the consultant.
            (80, 0.85f, Kind.Shoot, 750, 700, 0.6f), (90, 1.25f, Kind.Rush, 0, 0, 0.4f), (120, 0.85f, Kind.Both, 650, 0, 0.35f), (90, 0.8f, Kind.Shoot, 650, 600, 0.6f), (420, 1, Kind.Both, 600, 0, 0.08f),
        };
        public static Kind KindOf(int look) => Ways[look].kind;
        /// The paces are of this, out of what the movement's tuned to: see Slowed.
        const float Pace = 310, Flat = 450;

        /// No more than this many come at you at once, and those who do both wait for it to be quieter than that. Everybody else
        /// with something sharp waits about this far off for a turn.
        public const int Pack = 3, Quiet = 2;
        const float Wait = 460;
        static readonly System.Collections.Generic.HashSet<Hunter> pack = new();
        /// Anybody left in it who shouldn't be isn't coming.
        static int Coming { get { pack.RemoveWhere(h => !h || !h.Alive || h.Dormant || !h.alerted); return pack.Count; } }
        /// When the next of them may take aim. One bang after another, and not a firing squad.
        static float volley;
        const float Apart = 0.25f, Elbows = 95;

        /// The jump: from how near and how far, how long they crouch first, how fast they cover the ground, what it does if it lands,
        /// and how long they're down there getting their breath back.
        const float LeapFrom = 130, LeapTo = 340, Coil = 0.34f, LeapSpeed = 640, LeapHurt = 15, LeapReach = 52, Winded = 0.6f;
        /// For those who do both: how long a charge lasts, how much faster it is, how long between them, and what the butt of it does.
        const float Charge = 3, Charging = 1.45f, Temper = 5, Butt = 18;

        /// How much they lead a moving target: 0 where you are, 1 where you'll be.
        const float Lead = 0.5f;
        /// One shot this hard, or any blast that kills, and they come apart.
        const float GibDamage = 110;
        static readonly Vector3 Eye = new(0, 64, 0);
        /// Butcher, soldier, docker, fisherman: where his gun ends (the MUZZLE line blender/characters.py prints), and how he stands.
        static readonly (Vector3 muzzle, float crouch, float spread)[] Builds =
        {
            (new(5.8f, 46.7f, 26.6f), 0.45f, 6), (new(0.5f, 61.2f, 42), 0.65f, 0), (new(0.5f, 64, 41), 0.6f, 2), (new(0.5f, 60.9f, 42), 0.55f, 0),
            // Dressing gown, cook, nightdress; the association.
            (new(1.8f, 57.7f, 36.5f), 0.2f, 1), (new(-0.5f, 49.6f, 36.7f), 0.3f, 3), (new(1.4f, 54.9f, 39.7f), 0.2f, 1), (new(2.1f, 60.2f, 36), 0.6f, 1),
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
            // The hook, and the shovel; and a suitcase.
            (new(0, 48, 16), 0.6f, 2), (new(0, 48, 16), 0.6f, 3), (new(0, 48, 16), 0.2f, 1),
            // Sister, surgeon, porter, gas man, consultant.
            (new(5.3f, 49.4f, 20.1f), 0.5f, 0), (new(2.5f, 48.3f, 28), 0.7f, 2), (new(2.2f, 47.8f, 35.1f), 0.7f, 3), (new(3.8f, 49.7f, 26.3f), 0.5f, 3), (new(1.2f, 48.4f, 40.8f), 0.6f, 1),
        };

        /// Neighbours: they notice you this close, walk out of the front door, stare, and only then start shooting,
        /// from close up, with bird shot.
        const float NoticeRange = 1900, WalkOut = 1.1f, Stare = 2.3f, Pellets = 5, PelletDamage = 5, PelletLife = 0.8f;
        const int Docker = 2, Fisherman = 3, FirstNeighbour = 4, Cook = 5, Association = 7, Knifer = 8, Clerk = 9, Sailor = 10, Deckhand = 11, Medic = 12, Constable = 13, Riot = 14, Inspector = 15, FirstCommuter = 16, Guard = 18, Auditor = 19, Manager = 20, Handler = 21, Stoker = 22, Sister = 24, Surgeon = 25, Gasser = 27, Consultant = 28;
        /// The man who sold you, at home.
        public const int Partner = 23;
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

        static readonly string[] Nursing = { "BACK TO BED, MR. DAY", "HE'S NOT BEEN DISCHARGED", "VISITORS ONE AT A TIME", "WHO TOOK HIS DRIP OUT?", "YOU'LL OPEN YOUR STITCHES. GOOD", "THIS IS FOR YOUR OWN GOOD. WELL, SOMEBODY'S", "MIND THE FLOOR, IT'S CLEAN", "I NEED HELP IN HERE, AND A MOP" };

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
        public bool Harmless => look is (>= FirstCommuter and < Guard) or Partner;
        /// Not here yet: neither seen nor shot at until they're woken.
        public bool Dormant { get; private set; }
        /// Left behind, for good. You needn't go back for them.
        public bool Gone { get; private set; }
        /// Nobody with a gun: they come at you with something sharp, throw something, or run.
        bool Staff => look is Knifer or Clerk or (>= Inspector and < Guard) or Handler or Stoker or Partner or Surgeon;
        /// Something out of a bottle, and not out of a gun.
        bool Chemist => look is Medic or Gasser or Consultant;
        /// How much of them there is left, 0..1.
        public float Share => Mathf.Clamp01(health / Ways[look].health);
        /// Bird shot, from close up.
        bool Pelting => (Neighbour && look != Cook) || look == Deckhand;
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
        public static Hunter Spawn(Vector3 post, int index, int look, bool respawns, float? facing = null)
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
            hunter.warning.color = hunter.Chemist ? Dart : new Color(1, 0.45f, 0.12f);
            hunter.warning.range = 260;
            hunter.post = post;
            // Neighbours look out over the road, everyone else back the way you come.
            var altar = Movement.Flat(Levels.Altar - post);
            var attending = hunter.Staff && altar.magnitude < 450;
            hunter.startYaw = attending ? Mathf.Atan2(altar.x, altar.z) : !hunter.Neighbour ? Mathf.PI : post.x < 0 ? Mathf.PI / 2 : -Mathf.PI / 2;
            hunter.quirk = index * 0.618034f % 1;
            // One in three's looking the other way, or off to the side. You may as well get something for walking quietly.
            if (!attending && !hunter.Neighbour && !hunter.Harmless && hunter.quirk < 0.34f) hunter.startYaw += hunter.quirk < 0.14f ? Mathf.PI : hunter.quirk < 0.24f ? Mathf.PI / 2 : -Mathf.PI / 2;
            if (facing is { } way) hunter.startYaw = way * Mathf.Deg2Rad;
            hunter.strafe = index % 2 == 0 ? 1 : -1;
            hunter.respawns = respawns;
            hunter.path = new NavMeshPath();
            hunter.shout = look switch { Association => Official, Docker or Fisherman or Handler => Shift, Sailor or Deckhand or Stoker => Afloat, Medic => Medical, >= Sister and <= Consultant => Nursing, Constable or Riot => Police, Inspector => Fares, Guard => Secure, Auditor => Audited, Manager => Managed, Partner => null, >= FirstCommuter => Passing, Clerk => Sorry, Knifer => Loyal, _ => null };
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
            coil = aloft = -1;
            charge = 0;
            temper = Temper * (0.5f + quirk);
            pack.Remove(this);
            cooldown = AttackCooldown * (0.5f + quirk);
            body.dead = -1;
            body.gameObject.SetActive(true);
        }

        static MovementTuning Slowed()
        {
            if (tuning) return tuning;
            tuning = Instantiate(Kit.I.movement);
            tuning.walkSpeed = tuning.sprintSpeed = Flat;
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
            windup = coil = -1;
            burst = 0;
            cooldown = Mathf.Max(cooldown, seconds);
        }

        /// Shot by one of their own. That can't be let go.
        public void Crossfire(float amount, Vector3 direction, Hunter by)
        {
            Damage(amount * Cross, direction, Wound.Shot);
            if (Alive && !Staff && Sort != Kind.Rush && by.Alive) (foe, feud) = (by, Feud);
        }

        public bool SameAs(Hunter other) => look == other.look;

        float held;
        /// In the crouch before a jump, or -1; in the air; and whether it's caught you yet.
        float coil = -1, aloft = -1, charge, temper;
        bool caught;
        Kind Sort => Ways[look].kind;
        /// Coming for you by hand, just now.
        bool Close => Sort == Kind.Rush || charge > 0;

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

            if (Game.I.Unarmed)
            {
                Watch(Movement.Flat(player.Eye.position - state.position), dt);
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
            var sees = distance < (look == Association && !alerted ? NoticeRange : Staff && !alerted ? Candlelight : alerted ? SightRange : Unaware)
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
                if (Staff) noticed = Mathf.Max(noticed, 0) + dt;
                if (Harmless)
                {
                    if (noticed > Gape * (0.4f + quirk) && (retreat = to.magnitude < 1300)) way = Away(to);
                }
                else if (Staff && noticed <= Gape * (0.4f + quirk)) { } // taking it in
                else if (coil >= 0 || aloft >= 0) { }
                else if (Close) way = Rush(feet, to, sees, dt);
                else if (windup < 0 && burst == 0) way = March(feet, distance, sees, dt); // stood still to take aim: that's when to hit them
                way *= Ways[look].pace * (charge > 0 ? Charging : 1) * Pace / Flat;
                way = Room(way);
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
            if (aloft >= 0) (wish, jump) = (Vector2.zero, false);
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

            if (Harmless) return;
            if (Sort == Kind.Both) Lose(dt, sees && !foe, distance);
            if (Close)
            {
                if (!Leap(dt, player, feet, sees)) Stab(dt, player, sees ? distance : 9999);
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
                if (cooldown <= 0 && bowled <= 0 && held <= 0 && (!Pelting || distance < PeltFrom) && (!Staff || noticed > Gape) && Time.time >= volley)
                {
                    windup = 0;
                    volley = Time.time + Apart;
                }
            }
        }

        /// There, unless they're there.
        Vector3 Make(Vector3 goal, float dt) => Movement.Flat(goal - state.position).magnitude > 60 ? Towards(goal, dt) : Vector3.zero;

        /// For the ones with guns: a few steps at a time, never quite straight, to about as far off as they like to be. Come too near
        /// and they back away from you. Nobody runs rings round you.
        Vector3 March(Vector3 feet, float distance, bool sees, float dt)
        {
            var (_, _, _, near, leash, _) = Ways[look];
            near *= 0.8f + 0.5f * quirk; // or they'd all stop on the same line
            var posted = leash > 0 && !keen;
            bool Within(Vector3 at) => !posted || Movement.Flat(at - post).magnitude < leash;
            if (!sees) return Make(Within(known) ? known : post, dt);
            var to = Movement.Flat(feet - state.position);
            if (!Covered && !foe && distance < near * 0.6f) return Away(to);
            if ((stride -= dt) <= 0)
            {
                stride = Random.Range(0.6f, 1.3f);
                nearer = distance > near * 1.2f && Within(state.position);
                veer = Random.Range(-32f, 32f);
                aside = Covered || Random.value < 0.45f ? 0 : Random.value < 0.5f ? 0.6f : -0.6f;
            }
            if (!nearer || distance < near)
            {
                var side = Vector3.Cross(Vector3.up, to).normalized * aside;
                return Routes.Open(state.position, side * 90) ? side : Vector3.zero;
            }
            return Bent(Towards(feet, dt), veer);
        }

        /// Off straight by so many degrees, if there's room to be.
        Vector3 Bent(Vector3 way, float by)
        {
            var off = Quaternion.Euler(0, by, 0) * way;
            return Routes.Open(state.position, off * 90) ? off : way;
        }

        /// For the ones without: flat out, each from a slightly different side, if it's their turn. Otherwise about a bus's length off,
        /// waiting for one.
        Vector3 Rush(Vector3 feet, Vector3 to, bool sees, float dt)
        {
            if (lost > 2.5f) pack.Remove(this); // can't find you: somebody else might
            else if (sees && !pack.Contains(this) && held <= 0 && Coming < Pack) pack.Add(this);
            var far = to.magnitude;
            if (pack.Contains(this) || !sees) return far > 58 ? sees && far > LeapTo ? Bent(Towards(feet, dt), strafe * (12 + 26 * quirk)) : Make(known, dt) : Vector3.zero;
            return far < Wait * 0.8f ? Away(to) : far > Wait * (1.2f + 0.4f * quirk) ? Towards(feet, dt) : Vector3.zero;
        }

        /// Not through one another, and not all in one place.
        Vector3 Room(Vector3 way)
        {
            var push = Vector3.zero;
            foreach (var other in Game.I.Crowd)
            {
                if (other == this || !other.Alive || other.Dormant) continue;
                var off = Movement.Flat(state.position - other.state.position);
                if (off.sqrMagnitude < Elbows * Elbows && off.sqrMagnitude > 0.01f && Mathf.Abs(state.position.y - other.state.position.y) < 60) push += off.normalized * (1 - off.magnitude / Elbows);
            }
            var you = Movement.Flat(state.position - Here(Game.I.Player.State.position));
            if (you.sqrMagnitude is < 48 * 48 and > 0.01f && Mathf.Abs(state.position.y - Here(Game.I.Player.State.position).y) < 76) return you.normalized;
            if (push == Vector3.zero) return way;
            push = Vector3.ClampMagnitude(push, 0.6f);
            return Routes.Open(state.position, push.normalized * 60) ? Vector3.ClampMagnitude(way + push, Mathf.Max(way.magnitude, 0.45f)) : way;
        }

        /// Patience, for the ones who do both.
        void Lose(float dt, bool sees, float distance)
        {
            if (charge > 0)
            {
                if ((charge -= dt) > 0 && Alive) return;
                Calm();
            }
            else if (sees && (temper -= dt) <= 0 && windup < 0 && burst == 0 && distance < 1000 && Coming < Quiet)
            {
                charge = Charge;
                cooldown = 0;
                pack.Add(this);
                if (shout != null) Shout(shout[(number + 1) % shout.Length]);
            }
        }

        /// That's enough of that.
        void Calm()
        {
            (charge, windup, coil) = (0, -1, -1);
            temper = Temper * Random.Range(0.8f, 1.5f);
            cooldown = Mathf.Max(cooldown, 0.8f);
            pack.Remove(this);
        }

        /// How to leave the ground to come down `time` later over there.
        public static Vector3 Arc(Vector3 from, Vector3 to, float time, float gravity) => (to - from) / time + Vector3.up * (gravity * time / 2);

        /// Down, and then at you. Gone to one side by the time they land, and they're yours. False if they're not at it.
        bool Leap(float dt, Player player, Vector3 feet, bool sees)
        {
            var to = Movement.Flat(feet - state.position);
            if (aloft >= 0)
            {
                aloft += dt;
                if (!caught && !foe && player.State.dash == null && Vector3.Distance(state.position, feet) < LeapReach)
                {
                    caught = true;
                    Game.I.HurtPlayer(LeapHurt, look == Inspector ? "FARE DODGING" : "JUMPED ON");
                    Sfx.At("Clobber", Middle);
                }
                // Off you again, whether it hurt or not. Nobody ends up wearing anybody.
                if (to.magnitude < 46 && Mathf.Abs(feet.y - state.position.y) < 76) state.velocity = -to.normalized * 260 + Vector3.up * Mathf.Min(state.velocity.y, 60);
                if (aloft < 0.1f || !state.onGround) return true;
                aloft = -1;
                Stop(Winded);
                Turn();
                return true;
            }
            if (coil >= 0)
            {
                if ((coil += dt) < Coil) return true;
                coil = -1;
                var time = Mathf.Clamp(to.magnitude / LeapSpeed, 0.3f, 0.6f);
                // Where you will be, near enough, and no further than they can jump.
                var goal = state.position + Vector3.ClampMagnitude(to + Movement.Flat(going) * (time * Lead), LeapTo * 1.15f) - to.normalized * 36 + Vector3.up * Mathf.Clamp(feet.y - state.position.y, -200, 110);
                state.velocity = Arc(state.position, goal, time, Slowed().gravity);
                state.onGround = false;
                (aloft, caught) = (0, false);
                body.kick = -1.2f;
                Sfx.At("Swish", Middle);
                return true;
            }
            if (Sort != Kind.Rush || !sees || !pack.Contains(this) || !state.onGround || held > 0 || cooldown > 0 || windup >= 0 || Time.time < turn || (Staff && noticed <= Gape)
                || to.magnitude is < LeapFrom or > LeapTo || Mathf.Abs(feet.y - state.position.y) > 150) return false;
            coil = 0;
            turn = Time.time + StabTurn;
            return true;
        }

        /// Had a go. Somebody else's.
        void Turn()
        {
            pack.Remove(this);
            cooldown = Mathf.Max(cooldown, 0.9f + 0.5f * quirk);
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
                if (distance < StabFrom && cooldown <= 0 && held <= 0 && (!Staff || noticed > Gape) && Time.time >= turn)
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
            if (distance < StabReach && player.State.dash == null) Game.I.HurtPlayer(charge > 0 ? Butt : StabDamage, look switch { Inspector => "FARE DODGING", Knifer => "STABBED, AGAIN", Cook => "TESTED WITH A FORK", Handler => "HANDLED WITHOUT CARE", Surgeon => "ELECTIVE SURGERY", Consultant => "A SECOND OPINION", _ => "CLUBBED" });
            if (charge > 0) Calm();
        }

        /// While a scene has your eyes there's nobody to fight: whoever was after you stops, and looks, and gives you room.
        void Watch(Vector3 to, float dt)
        {
            (windup, coil, aloft, charge, burst) = (-1, -1, -1, 0, 0);
            if (alerted && to.magnitude > 1) yaw = Mathf.Atan2(to.x, to.z);
            previous = state.position;
            state = Movement.Step(state, new MoveInput { wish = alerted && to.magnitude < 170 ? Vector2.down * 0.4f : Vector2.zero, yaw = yaw }, Slowed(), dt);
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
            if (look is Constable or Guard or Auditor or Sister or Consultant)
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
            if (look == Gasser)
            {
                Slug.Throw(muzzle, low + Vector3.up * 8 + going * 0.3f, this, true);
                body.kick = 1;
                Fx.I.Smoke(muzzle, 14);
                Sfx.At("Launch", muzzle, 0.6f);
                return;
            }
            if (look == Clerk)
            {
                var hand = state.position + Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0) * new Vector3(8, 66, 14);
                Slug.Throw(hand, low + Vector3.up * 20 + going * 0.25f, this);
                body.kick = -1;
                Sfx.At("Swish", hand);
                return;
            }
            if (look is Medic or Consultant)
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
            else if (Staff) body.aim = Mathf.Lerp(body.aim, windup >= 0 ? 34 : coil >= 0 ? -22 : Harmless || !alerted ? -6 : 4, 1 - Mathf.Exp(-16 * dt));
            else if (alerted && Alive)
            {
                var to = mark - Vector3.up * 14 - (state.position + Eye);
                body.aim = Mathf.Lerp(body.aim, Mathf.Clamp(Mathf.Atan2(to.y, Movement.Flat(to).magnitude) * Mathf.Rad2Deg, -45, 50), 1 - Mathf.Exp(-10 * dt));
            }
            flash = Mathf.MoveTowards(flash, 0, dt * 12);
            body.kick = Mathf.MoveTowards(body.kick, 0, dt * 6);
            body.flinch = Mathf.MoveTowards(body.flinch, 0, dt * 4);
            var glow = windup >= 0 && !Close ? windup / Windup : 0;
            body.crouch = Mathf.Lerp(body.crouch, Builds[look].crouch + (coil >= 0 ? 0.9f : 0), 1 - Mathf.Exp(-18 * dt));
            body.brace = Mathf.Lerp(body.brace, windup >= 0 || coil >= 0 ? 1 : 0, 1 - Mathf.Exp(-12 * dt));
            body.Flash(flash * 0.8f);
            body.Seen = Alive && !Harmless && Game.I.Hearing;
            if (Staff || !muzzleGlow) return;
            muzzleGlow.SetColor("_EmissionColor", Color.Lerp(new Color(0.25f, 0.08f, 0.03f), Chemist ? Dart * 9 : new Color(9, 4, 1.2f), glow * glow));
            warning.enabled = glow > 0;
            warning.intensity = Fx.Bright(0.5f * glow);
        }
    }

    /// A hunter's glowing slug: slow enough to dodge. Dash and it goes straight through you.
    public class Slug : MonoBehaviour
    {
        public const float Speed = 1300, Damage = 15, Radius = 7;

        /// The biggest magnet in the country, while it's on: whatever's shot in there goes round to it.
        public static Vector3? Drawn;
        const float Bends = 4.5f, Pulls = 1500;

        float damage, drop;
        bool ether;
        Hunter surgeon, shooter;

        Vector3 velocity;
        float life;
        Material look;

        public static Slug Fire(Vector3 from, Vector3 direction, float damage = Damage, float life = 4, Hunter surgeon = null, Hunter by = null)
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
            return slug;
        }

        /// Something lit off the nearest table, in an arc. Slow, and it goes where you were.
        public static void Throw(Vector3 from, Vector3 to, Hunter by, bool ether = false)
        {
            const float gravity = 900, speed = 800, heat = 12;
            var time = Mathf.Clamp(Vector3.Distance(from, to) / speed, 0.5f, 1.6f);
            var arc = Hunter.Arc(from, to, time, gravity);
            var jar = Fire(from, arc / Speed, heat, 4, null, by);
            jar.drop = gravity;
            jar.ether = ether;
            jar.look.SetColor("_BaseColor", ether ? Hunter.Dart * 2 : new Color(3, 1.5f, 0.5f));
            jar.transform.localScale *= 1.4f;
        }

        /// A jar doesn't just stop.
        void Smash(Vector3 at)
        {
            if (drop == 0) return;
            if (ether)
            {
                Ether.Put(at);
                Sfx.At("Fizz", at);
                Sfx.At("Clank", at, 0.5f);
                return;
            }
            Fx.I.Flash(at, new Color(1, 0.5f, 0.15f), 320, 0.25f, 1.4f);
            for (var i = 0; i < 5; i++) Fx.I.Smoke(at + Random.insideUnitSphere * 18, 16);
            Sfx.At("Clank", at, 0.7f);
        }

        void FixedUpdate()
        {
            var dt = Time.fixedDeltaTime;
            var player = Game.I.Player;
            velocity += Vector3.down * drop * dt;
            if (Drawn is { } magnet && drop == 0) velocity = Vector3.RotateTowards(velocity, magnet - transform.position, Bends * dt * Mathf.Clamp01(1 - Vector3.Distance(magnet, transform.position) / Pulls), 0);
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
                Game.I.HurtPlayer(damage, surgeon ? "SURGICAL COMPLICATIONS" : ether ? "ANAESTHETIC" : drop > 0 ? "CANDLE" : "GUNSHOT");
                Smash(at);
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
            if (World.CastRay(from, travel, out var hit))
            {
                Fx.I.Dust(hit.point, hit.normal);
                Smash(hit.point);
            }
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
