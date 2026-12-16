-- ==========================================================
-- Stage & Sounds - PostgreSQL Stored Procedures, Functions & Triggers
-- Run this script in your Supabase SQL Editor (safe to re-run)
-- ==========================================================

-- Audit table populated automatically by ticket triggers
CREATE TABLE IF NOT EXISTS ticket_audit_log (
    audit_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticket_id INTEGER,
    concert_id INTEGER,
    customer_name VARCHAR(100),
    action VARCHAR(20) NOT NULL,
    price NUMERIC(10, 2),
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================================
-- TRIGGERS
-- ==========================================================

-- 1. Ensure festival end_date >= start_date and concerts stay inside festival dates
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


-- 2. Ensure every concert falls inside its festival's start_date and end_date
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


-- 3. Validate ticket price/type and auto-fill purchase_date if omitted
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


-- 4. Automatically log every ticket sale or deletion into ticket_audit_log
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


-- ==========================================================
-- STORED PROCEDURES & FUNCTIONS
-- ==========================================================

-- Procedure 1: Safely delete a festival and all child concerts/tickets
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


-- Procedure 2: Safely delete a concert and its artist links/tickets
CREATE OR REPLACE PROCEDURE delete_concert_cascade(p_concert_id INTEGER)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM tickets WHERE concert_id = p_concert_id;
    DELETE FROM concert_artists WHERE concert_id = p_concert_id;
    DELETE FROM concerts WHERE concert_id = p_concert_id;
END;
$$;


-- Function 1: Sell a ticket (validates concert and inserts ticket, returning ticket_id)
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


-- Function 2: Calculate total revenue for a single festival
CREATE OR REPLACE FUNCTION get_festival_revenue(p_festival_id INTEGER)
RETURNS NUMERIC(10, 2)
LANGUAGE sql
AS $$
    SELECT COALESCE(SUM(t.price), 0.00)::NUMERIC(10, 2)
    FROM concerts c
    JOIN tickets t ON c.concert_id = t.concert_id
    WHERE c.festival_id = p_festival_id;
$$;
