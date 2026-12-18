select order_id, count(*) as copies
from orders
group by order_id
having count(*) > 1;
