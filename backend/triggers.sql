-- ============================================================
-- TRIGGER: Prevent unverified farmers from listing products
-- ============================================================
-- This trigger fires BEFORE INSERT on the products table.
-- It checks the farmer_profiles table to see if the farmer
-- is verified (verified = TRUE). If not, the insert is blocked.
-- ============================================================

DELIMITER $$

-- Block INSERT of products by unverified farmers
DROP TRIGGER IF EXISTS trg_block_unverified_farmer_product_insert$$

CREATE TRIGGER trg_block_unverified_farmer_product_insert
BEFORE INSERT ON products
FOR EACH ROW
BEGIN
    DECLARE farmer_verified BOOLEAN;

    SELECT verified INTO farmer_verified
    FROM farmer_profiles
    WHERE farmer_id = NEW.farmer_id;

    IF farmer_verified IS NULL OR farmer_verified = FALSE THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Farmer must be verified by admin before listing products';
    END IF;
END$$

-- Block UPDATE of products (e.g. re-listing) by unverified farmers
DROP TRIGGER IF EXISTS trg_block_unverified_farmer_product_update$$

CREATE TRIGGER trg_block_unverified_farmer_product_update
BEFORE UPDATE ON products
FOR EACH ROW
BEGIN
    DECLARE farmer_verified BOOLEAN;

    SELECT verified INTO farmer_verified
    FROM farmer_profiles
    WHERE farmer_id = NEW.farmer_id;

    IF farmer_verified IS NULL OR farmer_verified = FALSE THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Farmer must be verified by admin before updating products';
    END IF;
END$$

DELIMITER ;
