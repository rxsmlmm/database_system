USE artistmanagement;

DROP TRIGGER IF EXISTS check_work_release_date;

DELIMITER $$
CREATE TRIGGER check_work_release_date
BEFORE INSERT ON ArtistWork
FOR EACH ROW
BEGIN
    DECLARE artist_debut DATE;
    DECLARE work_release DATE;
    
    SELECT debutdate INTO artist_debut FROM Artist WHERE artistid = NEW.artistid;
    SELECT releasedate INTO work_release FROM Work WHERE workid = NEW.workid;
    
    IF artist_debut IS NOT NULL AND work_release < artist_debut THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = '作品发行日期不能早于艺人出道日期';
    END IF;
END$$
DELIMITER ;

USE artistmanagement;

DROP PROCEDURE IF EXISTS UpdateRevenueShare;

DELIMITER $$
CREATE PROCEDURE UpdateRevenueShare(
    IN p_artistid INT,
    IN p_percent DECIMAL(5,2)
)
BEGIN
    DECLARE current_share DECIMAL(5,2);
    
    SELECT revenueshare INTO current_share
    FROM Contract
    WHERE artistid = p_artistid AND isactive = TRUE
    LIMIT 1;
    
    IF current_share IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '未找到该艺人的有效合约';
    END IF;
    
    IF current_share + p_percent > 80 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '分成比例不能超过80%';
    END IF;
    
    IF current_share + p_percent < 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '分成比例不能为负数';
    END IF;
    
    UPDATE Contract
    SET revenueshare = current_share + p_percent
    WHERE artistid = p_artistid AND isactive = TRUE;
END$$
DELIMITER ;