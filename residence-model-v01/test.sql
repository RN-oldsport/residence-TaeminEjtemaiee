-- Run only on a fresh isolated schema. All fixtures roll back.
BEGIN;
SET LOCAL search_path=residence,public;
INSERT INTO property(org_ref,title,zone) VALUES ('org','test','Asia/Tehran');
INSERT INTO unit(property_id,code,capacity) SELECT id,'A',3 FROM property WHERE title='test';
INSERT INTO night_calendar(unit_id,night,state) SELECT id,'2030-01-01','open' FROM unit WHERE code='A';
INSERT INTO booking(org_ref,state) VALUES ('test','draft');
INSERT INTO operation(booking_id,kind,applicant_ref,guest_ref,request_key,state) SELECT id,'new','a','g','test-key','pending' FROM booking WHERE org_ref='test';
INSERT INTO ticket(org_ref,problem_key,category,priority,state,source) VALUES ('test','problem','issue',1,'open','user');
DO $$ BEGIN BEGIN INSERT INTO ticket(org_ref,problem_key,category,priority,state,source) VALUES ('test','problem','issue',2,'open','system'); RAISE EXCEPTION 'duplicate ticket'; EXCEPTION WHEN unique_violation THEN NULL; END; BEGIN INSERT INTO operation(booking_id,kind,applicant_ref,guest_ref,request_key,state) SELECT id,'new','a','g','test-key','pending' FROM booking WHERE org_ref='test'; RAISE EXCEPTION 'duplicate operation'; EXCEPTION WHEN unique_violation THEN NULL; END; END $$;
INSERT INTO config(org_ref,kind,state) VALUES ('test','new','draft');
INSERT INTO policy(config_id,revision,starts,publish_vote,booking_vote,rules,state) SELECT id,1,now(),false,false,'{}','active' FROM config;
INSERT INTO listing(property_id) SELECT id FROM property;
INSERT INTO listing_unit(listing_id,unit_id) SELECT l.id,u.id FROM listing l,unit u;
INSERT INTO offer(listing_id,policy_id,revision,capacity,included,extra_fee,mode,state) SELECT l.id,p.id,1,3,2,200,'instant','active' FROM listing l,policy p;
INSERT INTO request_version(operation_id,seq,offer_id,unit_id,arrival,departure,guests) SELECT o.id,1,f.id,u.id,'2030-01-01','2030-01-02',3 FROM operation o,offer f,unit u;
INSERT INTO hold(request_version_id,unit_id,expires,state) SELECT r.id,u.id,now()+interval '10 minutes','active' FROM request_version r,unit u;
INSERT INTO allocation(unit_id,night,hold_id) SELECT unit_id,'2030-01-01',id FROM hold;
DO $$ BEGIN BEGIN INSERT INTO allocation(unit_id,night,hold_id) SELECT unit_id,'2030-01-01',id FROM hold; RAISE EXCEPTION 'double booking'; EXCEPTION WHEN unique_violation THEN NULL; END; END $$;
UPDATE allocation SET released_at=now();
INSERT INTO allocation(unit_id,night,hold_id) SELECT unit_id,'2030-01-01',id FROM hold;
INSERT INTO rate(offer_id,night,amount,currency) SELECT id,'2030-01-01',1000,'IRR' FROM offer;
INSERT INTO quote(request_version_id,amount,currency,terms) SELECT id,1200,'IRR','{}' FROM request_version;
INSERT INTO quote_night(quote_id,rate_id,night,guests,included,capacity,base,extra_fee) SELECT q.id,r.id,r.night,3,2,3,r.amount,200 FROM quote q,rate r;
DO $$ BEGIN IF (SELECT total FROM quote_night) IS DISTINCT FROM 1200 THEN RAISE EXCEPTION 'price'; END IF; BEGIN UPDATE quote_night SET guests=4; RAISE EXCEPTION 'over capacity'; EXCEPTION WHEN check_violation THEN NULL; END; END $$;
SELECT 'PASS' AS test_result;
ROLLBACK;

