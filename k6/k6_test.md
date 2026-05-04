PS C:\Users\yfric\Desktop\Distributedsystem\Projekt-Lernkarten\swipelearning> & "C:\Program Files\k6\k6.exe" run k6/load_test.js

         /\      Grafana   /‾‾/  
    /\  /  \     |\  __   /  /   
   /  \/    \    | |/ /  /   ‾‾\ 
  /          \   |   (  |  (‾)  |
 / __________ \  |_|\_\  \_____/ 


     execution: local
        script: k6/load_test.js
        output: -

     scenarios: (100.00%) 1 scenario, 20 max VUs, 1m20s max duration (incl. graceful stop):
              * default: Up to 20 looping VUs for 50s over 3 stages (gracefulRampDown: 30s, gracefulStop: 30s)

INFO[0050] Load test complete. Check thresholds above for pass/fail.  source=console


  █ THRESHOLDS 

    error_rate
    ✓ 'rate<0.05' rate=0.00%

    http_req_duration
    ✓ 'p(95)<500' p(95)=8.09ms


  █ TOTAL RESULTS 

    checks_total.......: 2922    57.337722/s
    checks_succeeded...: 100.00% 2922 out of 2922
    checks_failed......: 0.00%   0 out of 2922

    ✓ registered
    ✓ logged in
    ✓ deck created
    ✓ decks status 200
    ✓ decks is array
    ✓ health ok

    CUSTOM
    deck_list_latency..............: avg=6.21ms   min=3ms      med=6ms      max=24ms     p(90)=8ms      p(95)=9ms     
    error_rate.....................: 0.00%  0 out of 973

    HTTP
    http_req_duration..............: avg=4.45ms   min=1.05ms   med=3.86ms   max=224.34ms p(90)=7.12ms   p(95)=8.09ms  
      { expected_response:true }...: avg=4.45ms   min=1.05ms   med=3.86ms   max=224.34ms p(90)=7.12ms   p(95)=8.09ms  
    http_req_failed................: 0.00%  0 out of 1949
    http_reqs......................: 1949   38.244771/s

    EXECUTION
    iteration_duration.............: avg=509.07ms min=505.74ms med=508.72ms max=535.76ms p(90)=511.23ms p(95)=512.25ms
    iterations.....................: 973    19.092951/s
    vus............................: 2      min=1         max=19
    vus_max........................: 20     min=20        max=20

    NETWORK
    data_received..................: 515 kB 10 kB/s
    data_sent......................: 325 kB 6.4 kB/s




running (0m51.0s), 00/20 VUs, 973 complete and 0 interrupted iterations
default ✓ [======================================] 00/20 VUs  50s
PS C:\Users\yfric\Desktop\Distributedsystem\Projekt-Lernkarten\swipelearning> 





