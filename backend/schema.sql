-- ==========================================================
-- Stage & Sounds (musicfestivaldb) - Supabase PostgreSQL Schema
-- Exact tables matching your Database II project design
-- ==========================================================

-- 1. Roles
CREATE TABLE IF NOT EXISTS roles (
    role_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL
);

-- 2. Users
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    role_id INTEGER,
    CONSTRAINT fk_users_role
        FOREIGN KEY (role_id)
        REFERENCES roles(role_id)
);

-- 3. Festivals
CREATE TABLE IF NOT EXISTS festivals (
    festival_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    festival_name VARCHAR(100) NOT NULL,
    location VARCHAR(100),
    start_date DATE,
    end_date DATE
);

-- 4. Concerts
CREATE TABLE IF NOT EXISTS concerts (
    concert_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    festival_id INTEGER,
    concert_name VARCHAR(100),
    concert_date TIMESTAMP,
    venue VARCHAR(100),
    CONSTRAINT fk_concerts_festival
        FOREIGN KEY (festival_id)
        REFERENCES festivals(festival_id)
);

-- 5. Artists
CREATE TABLE IF NOT EXISTS artists (
    artist_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    artist_name VARCHAR(100),
    genre VARCHAR(50),
    country VARCHAR(50)
);

-- 6. Concert Artists
CREATE TABLE IF NOT EXISTS concert_artists (
    concert_artist_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    concert_id INTEGER,
    artist_id INTEGER,
    performance_time TIMESTAMP,
    CONSTRAINT fk_concertartists_concert
        FOREIGN KEY (concert_id)
        REFERENCES concerts(concert_id),
    CONSTRAINT fk_concertartists_artist
        FOREIGN KEY (artist_id)
        REFERENCES artists(artist_id)
);

-- 7. Tickets
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    concert_id INTEGER,
    customer_name VARCHAR(100),
    ticket_type VARCHAR(50),
    price NUMERIC(10,2),
    purchase_date DATE,
    CONSTRAINT fk_tickets_concert
        FOREIGN KEY (concert_id)
        REFERENCES concerts(concert_id)
);

-- ==========================================================
-- Seed Data
-- ==========================================================

INSERT INTO roles (role_id, role_name) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Admin'),
    (2, 'Event Manager'),
    (3, 'Ticket Officer'),
    (4, 'Customer')
ON CONFLICT (role_id) DO NOTHING;

INSERT INTO users (user_id, username, password, full_name, email, role_id) OVERRIDING SYSTEM VALUE VALUES
    (101, 'administrator', 'admin12345', 'Sarah Wellington', 'sarah@festival.com', 1),
    (102, 'headmanager', 'hmanager123', 'Michael Timwoods', 'michael@festival.com', 2),
    (103, 'ticket_admin', 'ticket1234', 'Tyson Fury', 'emma@festival.com', 3),
    (104, 'james00', 'customer123', 'James Smith', 'james@gmail.com', 4),
    (106, 'oliviaT', 'customer123', 'Olivia Taylor', 'olivia@gmail.com', 4),
    (107, 'Tayskippp', 'customer123', 'Tay Skipp', 'skippp@gmail.com', 4),
    (108, 'KingT07', 'customer123', 'Tomi King', 'kingT@gmail.com', 4),
    (109, 'Emi_white', 'customer123', 'Emily White', 'Emily@gmail.com', 4),
    (110, 'GreenN', 'customer123', 'Noah Green', 'Green@gmail.com', 4),
    (111, 'deleali01', 'customer123', 'Dele Ali', 'alidele@gmail.com', 4),
    (112, 'Sophia04', 'customer123', 'Sophia Clark', 'Sclark@gmail.com', 4)
ON CONFLICT (user_id) DO NOTHING;

INSERT INTO festivals (festival_id, festival_name, location, start_date, end_date) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Summer Beats Festival', 'Miami', '2026-06-12', '2026-06-14'),
    (2, 'Rock Nation Live', 'Los Angeles', '2026-07-20', '2026-07-22'),
    (3, 'Jazz in the Park', 'Chicago', '2026-08-05', '2026-08-06'),
    (4, 'Afro Nation', 'Portugal', '2026-10-29', '2026-11-01'),
    (5, 'Detty December', 'Nigeria', '2026-12-20', '2026-12-24')
ON CONFLICT (festival_id) DO NOTHING;

INSERT INTO concerts (concert_id, festival_id, concert_name, venue, concert_date) OVERRIDING SYSTEM VALUE VALUES
    (201, 1, 'Opening Night Concert', 'Madison Arena', '2026-06-12 18:00:00'),
    (202, 1, 'Summer Pop Show', 'Madison Arena', '2026-06-13 19:00:00'),
    (203, 2, 'Rock Legends Concert', 'Sunset Stadium', '2026-07-20 20:00:00'),
    (204, 3, 'Evening Jazz Session', 'Chicago Park Hall', '2026-08-05 19:30:00'),
    (205, 4, 'AfroPOP Night', 'Casa da Musica', '2026-10-29 21:00:00'),
    (206, 5, 'December Nights', 'T B Square', '2026-12-20 21:00:00')
ON CONFLICT (concert_id) DO NOTHING;

INSERT INTO artists (artist_id, artist_name, genre, country) OVERRIDING SYSTEM VALUE VALUES
    (301, 'Taylor Swift', 'Pop', 'USA'),
    (302, 'Electric Pulse', 'EDM', 'UK'),
    (303, 'The Rockers', 'Rock', 'USA'),
    (304, 'Jazz Masters', 'Jazz', 'Canada'),
    (305, 'Wizkid', 'Afrobeats', 'Nigeria')
ON CONFLICT (artist_id) DO NOTHING;

INSERT INTO concert_artists (concert_artist_id, concert_id, artist_id, performance_time) OVERRIDING SYSTEM VALUE VALUES
    (1, 201, 301, '2026-06-12 18:30:00'),
    (2, 202, 301, '2026-06-13 19:30:00'),
    (3, 203, 303, '2026-07-20 20:15:00'),
    (4, 204, 304, '2026-08-05 19:45:00'),
    (5, 205, 302, '2026-10-29 21:15:00'),
    (6, 206, 305, '2026-12-20 22:00:00')
ON CONFLICT (concert_artist_id) DO NOTHING;

INSERT INTO tickets (ticket_id, concert_id, customer_name, ticket_type, price, purchase_date) OVERRIDING SYSTEM VALUE VALUES
    (5001, 201, 'James Smith', 'VIP', 150.00, '2026-05-10'),
    (5002, 201, 'Olivia Taylor', 'Regular', 75.00, '2026-05-12'),
    (5003, 202, 'Tay Skipp', 'VIP', 150.00, '2026-05-18'),
    (5004, 203, 'Emily White', 'Regular', 85.00, '2026-06-22'),
    (5005, 203, 'Emily White', 'Regular', 85.00, '2026-06-22'),
    (5006, 204, 'Noah Green', 'Regular', 70.00, '2026-07-01'),
    (5007, 205, 'Sophia Clark', 'VIP', 180.00, '2026-08-20'),
    (5008, 206, 'Dele Ali', 'Regular', 95.00, '2026-08-23'),
    (5009, 206, 'Tomi King', 'Regular', 95.00, '2026-10-16')
ON CONFLICT (ticket_id) DO NOTHING;

-- Sync identity sequences so future inserts get the next available ID
SELECT setval(pg_get_serial_sequence('roles', 'role_id'), (SELECT COALESCE(MAX(role_id), 1) FROM roles));
SELECT setval(pg_get_serial_sequence('users', 'user_id'), (SELECT COALESCE(MAX(user_id), 1) FROM users));
SELECT setval(pg_get_serial_sequence('festivals', 'festival_id'), (SELECT COALESCE(MAX(festival_id), 1) FROM festivals));
SELECT setval(pg_get_serial_sequence('concerts', 'concert_id'), (SELECT COALESCE(MAX(concert_id), 1) FROM concerts));
SELECT setval(pg_get_serial_sequence('artists', 'artist_id'), (SELECT COALESCE(MAX(artist_id), 1) FROM artists));
SELECT setval(pg_get_serial_sequence('concert_artists', 'concert_artist_id'), (SELECT COALESCE(MAX(concert_artist_id), 1) FROM concert_artists));
SELECT setval(pg_get_serial_sequence('tickets', 'ticket_id'), (SELECT COALESCE(MAX(ticket_id), 1) FROM tickets));

-- ==========================================================
-- Stored Procedures, Functions & Triggers
-- ==========================================================

CREATE TABLE IF NOT EXISTS ticket_audit_log (
    audit_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticket_id INTEGER,
    concert_id INTEGER,
    customer_name VARCHAR(100),
    action VARCHAR(20) NOT NULL,
    price NUMERIC(10, 2),
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE OR REPLACE FUNCTION fn_check_festival_dates()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.end_date < NEW.start_date THEN
        RAISE EXCEPTION 'End date (%) cannot be before start date (%).', NEW.end_date, NEW.start_date;
    END IF;

    IF TG_OP = 'UPDATE' THEN
        IF EXISTS (
            SELECT 1
            FROM concerts
            WHERE festival_id = NEW.festival_id
              AND (concert_date::date < NEW.start_date OR concert_date::date > NEW.end_date)
        ) THEN
            RAISE EXCEPTION 'Festival dates must include all of its scheduled concerts.';
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_check_festival_dates ON festivals;
CREATE TRIGGER trg_check_festival_dates
BEFORE INSERT OR UPDATE ON festivals
FOR EACH ROW
EXECUTE FUNCTION fn_check_festival_dates();

CREATE OR REPLACE FUNCTION fn_check_concert_dates()
RETURNS TRIGGER AS $$
DECLARE
    v_start DATE;
    v_end DATE;
BEGIN
    SELECT start_date, end_date
    INTO v_start, v_end
    FROM festivals
    WHERE festival_id = NEW.festival_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Festival ID % does not exist.', NEW.festival_id;
    END IF;

    IF NEW.concert_date::date < v_start OR NEW.concert_date::date > v_end THEN
        RAISE EXCEPTION 'Concert date (%) must fall between % and %.', NEW.concert_date::date, v_start, v_end;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_check_concert_dates ON concerts;
CREATE TRIGGER trg_check_concert_dates
BEFORE INSERT OR UPDATE ON concerts
FOR EACH ROW
EXECUTE FUNCTION fn_check_concert_dates();

CREATE OR REPLACE FUNCTION fn_validate_ticket()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.price IS NULL OR NEW.price <= 0 THEN
        RAISE EXCEPTION 'Ticket price must be greater than zero.';
    END IF;

    IF NEW.ticket_type NOT IN ('Regular', 'VIP', 'Student', 'Standard') THEN
        RAISE EXCEPTION 'Invalid ticket type: %.', NEW.ticket_type;
    END IF;

    IF NEW.purchase_date IS NULL THEN
        NEW.purchase_date := CURRENT_DATE;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_validate_ticket ON tickets;
CREATE TRIGGER trg_validate_ticket
BEFORE INSERT OR UPDATE ON tickets
FOR EACH ROW
EXECUTE FUNCTION fn_validate_ticket();

CREATE OR REPLACE FUNCTION fn_audit_ticket_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO ticket_audit_log (ticket_id, concert_id, customer_name, action, price)
        VALUES (NEW.ticket_id, NEW.concert_id, NEW.customer_name, 'SOLD', NEW.price);
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO ticket_audit_log (ticket_id, concert_id, customer_name, action, price)
        VALUES (OLD.ticket_id, OLD.concert_id, OLD.customer_name, 'DELETED', OLD.price);
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_ticket_changes ON tickets;
CREATE TRIGGER trg_audit_ticket_changes
AFTER INSERT OR DELETE ON tickets
FOR EACH ROW
EXECUTE FUNCTION fn_audit_ticket_changes();

CREATE OR REPLACE PROCEDURE delete_festival_cascade(p_festival_id INTEGER)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM tickets
    WHERE concert_id IN (
        SELECT concert_id FROM concerts WHERE festival_id = p_festival_id
    );

    DELETE FROM concert_artists
    WHERE concert_id IN (
        SELECT concert_id FROM concerts WHERE festival_id = p_festival_id
    );

    DELETE FROM concerts WHERE festival_id = p_festival_id;
    DELETE FROM festivals WHERE festival_id = p_festival_id;
END;
$$;

CREATE OR REPLACE PROCEDURE delete_concert_cascade(p_concert_id INTEGER)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM tickets WHERE concert_id = p_concert_id;
    DELETE FROM concert_artists WHERE concert_id = p_concert_id;
    DELETE FROM concerts WHERE concert_id = p_concert_id;
END;
$$;

CREATE OR REPLACE FUNCTION sell_ticket(
    p_concert_id INTEGER,
    p_customer_name VARCHAR,
    p_ticket_type VARCHAR,
    p_price NUMERIC,
    p_purchase_date DATE DEFAULT CURRENT_DATE
)
RETURNS INTEGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_ticket_id INTEGER;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM concerts WHERE concert_id = p_concert_id) THEN
        RAISE EXCEPTION 'Concert ID % does not exist.', p_concert_id;
    END IF;

    INSERT INTO tickets (concert_id, customer_name, ticket_type, price, purchase_date)
    VALUES (p_concert_id, p_customer_name, p_ticket_type, p_price, p_purchase_date)
    RETURNING ticket_id INTO v_ticket_id;

    RETURN v_ticket_id;
END;
$$;

CREATE OR REPLACE FUNCTION get_festival_revenue(p_festival_id INTEGER)
RETURNS NUMERIC(10, 2)
LANGUAGE sql
AS $$
    SELECT COALESCE(SUM(t.price), 0.00)::NUMERIC(10, 2)
    FROM concerts c
    JOIN tickets t ON c.concert_id = t.concert_id
    WHERE c.festival_id = p_festival_id;
$$;
