from app import server
from experiments.queue_unlocked import join, take

server.join = join
server.take = take
server.main()
