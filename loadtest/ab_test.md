PS C:\Users\yfric\Desktop\Distributedsystem\Projekt-Lernkarten\swipelearning> docker run --rm httpd:alpine ab -n 1000 -c 100 http://host.docker.internal/api/health
Unable to find image 'httpd:alpine' locally
alpine: Pulling from library/httpd
4ca6f6797e45: Pull complete 
b989da80e210: Pull complete 
4f4fb700ef54: Pull complete 
7b3c5d639c11: Pull complete 
41c15f5ba584: Pull complete 
719e56c8c985: Pull complete 
Digest: sha256:968c8b4098fcecb473762b45f6c541a3b2b2cfab2caccb1edbd2cece071ef160
Status: Downloaded newer image for httpd:alpine
This is ApacheBench, Version 2.3 <$Revision: 1923142 $>
Copyright 1996 Adam Twiss, Zeus Technology Ltd, http://www.zeustech.net/
Licensed to The Apache Software Foundation, http://www.apache.org/

Benchmarking host.docker.internal (be patient)
Completed 100 requests
Completed 200 requests
Completed 300 requests
Completed 400 requests
Completed 500 requests
Completed 600 requests
Completed 700 requests
Completed 800 requests
Completed 900 requests
Completed 1000 requests
Finished 1000 requests


Server Software:        nginx/1.27.5
Server Hostname:        host.docker.internal
Server Port:            80

Document Path:          /api/health
Document Length:        49 bytes

Concurrency Level:      100
Time taken for tests:   0.816 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      198000 bytes
HTML transferred:       49000 bytes
Requests per second:    1225.30 [#/sec] (mean)
Time per request:       81.613 [ms] (mean)
Time per request:       0.816 [ms] (mean, across all concurrent requests)
Transfer rate:          236.92 [Kbytes/sec] received

Connection Times (ms)
              min  mean[+/-sd] median   max
Connect:        1    5   7.6      3      37
Processing:     8   72  24.0     68     131
Waiting:        4   72  24.0     67     130
Total:         11   77  22.7     72     133

Percentage of the requests served within a certain time (ms)
  50%     72
  66%     92
  75%     97
  80%    100
  90%    108
  95%    113
  98%    121
  99%    124
 100%    133 (longest request)
PS C:\Users\yfric\Desktop\Distributedsystem\Projekt-Lernkarten\swipelearning> 
