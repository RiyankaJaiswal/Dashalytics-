-- Q1 Total and average loss by attack type
SELECT attack_type, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY attack_type ORDER BY total_loss DESC;

-- Q2 Loss by target industry
SELECT industry, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY industry ORDER BY total_loss DESC;

-- Q3 Incidents and loss per year
SELECT year, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY year ORDER BY year;

-- Q4 Loss by country
SELECT country, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY country ORDER BY total_loss DESC;

-- Q5 Resolution time by defense mechanism
SELECT defense, COUNT(*) n, ROUND(AVG(resolution_h),2) avg_hours FROM incidents GROUP BY defense ORDER BY avg_hours;

-- Q6 Resolution time by vulnerability type
SELECT vuln, COUNT(*) n, ROUND(AVG(resolution_h),2) avg_hours FROM incidents GROUP BY vuln ORDER BY avg_hours DESC;

-- Q7 Affected users by attack type
SELECT attack_type, SUM(users) total_users, ROUND(AVG(users)) avg_users FROM incidents GROUP BY attack_type ORDER BY total_users DESC;

-- Q8 Industry x attack source (incident counts)
SELECT industry, source, COUNT(*) n FROM incidents GROUP BY industry, source ORDER BY n DESC LIMIT 10;

-- Q9 Top 5 costliest incidents
SELECT country, year, attack_type, industry, loss_musd FROM incidents ORDER BY loss_musd DESC LIMIT 5;

-- Q10 China 2018 incidents (check slide figure)
SELECT COUNT(*) n, ROUND(SUM(loss_musd),2) total, ROUND(AVG(loss_musd),2) avg, MAX(loss_musd) max_single FROM incidents WHERE country='China' AND year=2018;

