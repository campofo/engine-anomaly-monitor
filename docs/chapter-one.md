# CHAPTER ONE

## INTRODUCTION

### 1.1 Background to the Study

Road transport in Ghana depends heavily on used petrol vehicles. In 2023, the
Deputy Minister of Trade and Industry reported that the country imports about
100,000 cars a year, and that roughly 90 percent of those imports are used [1].
This matters for maintenance. Used vehicles enter service with widely different
ages, mileage histories, prior repairs, and levels of electronic diagnostic
support. For a private owner, a taxi or ride-hailing driver, or a small
institutional fleet in cities such as Accra, Kumasi, Tema, and Takoradi, a sudden
engine fault means repair bills, downtime, lost income, and stranded passengers.

Ghanaian fleet-maintenance research points the same way. Seniwoliba and Awuni
studied a public university fleet and recorded frequent breakdowns, vehicles left
idle at mechanic shops, and high costs tied to a weak maintenance culture, delayed
funding, spare-parts inflation, substandard materials, vehicle age, and limited
technician skills [2]. An earlier Department for International Development report
on Ghana treated maintenance cost as important enough to model vehicle operating
costs directly [3]. The pattern is consistent. Owners need affordable ways to
catch developing faults early, before a breakdown forces the issue.

Modern petrol vehicles already carry electronic sensing and control. The
Electronic Control Unit (ECU) manages fuel injection, ignition timing, idle speed,
and emissions monitoring, while On-Board Diagnostics II (OBD-II) standardises
access to diagnostic data and Diagnostic Trouble Codes (DTCs) for emissions-related
faults [4]-[6]. OBD-II was not designed as a vibration-based predictive-maintenance
system. The SAE J1979 and ISO 15031-5 standards define OBD communication for
legislated emissions diagnostics, and SAE J2012 defines the trouble-code structures
themselves [5], [6]. Recent research notes that methods built mainly on DTC
sequences can miss contextual sensor information such as temperature and other
operating-condition data [7]. Ordinary fault-code reading therefore rarely has the
granularity to detect subtle mechanical degradation before it becomes serious.

Physical signals offer another route to engine condition. Excessive vibration can
indicate imbalance, mechanical looseness, misfire, worn mounts, or other abnormal
rotating-component behaviour, and a rising temperature can point to cooling-system
faults, friction, poor lubrication, or sustained overload. Studies of machine fault
diagnosis and vehicle health monitoring show that vibration features, paired with
machine-learning methods, support both fault detection and predictive maintenance
[8]-[11]. Internet of Things (IoT) platforms strengthen this further by enabling
continuous acquisition, remote transmission, live visualisation, and automated
alerting.

This project responds with a low-cost, IoT-based prototype for early anomaly
detection in petrol internal-combustion car engines. The work is carried out under
controlled test conditions, using an externally mounted accelerometer and
temperature sensor on a petrol-engine setup. The prototype collects vibration and
temperature data, extracts statistical and frequency-domain features, applies an
unsupervised anomaly-detection model, and raises alerts through a dashboard. It
does not replace factory ECU diagnostics. Instead, it adds a second layer, reading
physical engine-condition data directly from the engine area and using machine
learning to flag early departures from normal operation.

### 1.2 Problem Statement

Most car owners and small fleet operators in Ghana have no affordable way to
monitor a petrol engine's condition continuously. Maintenance decisions rest on
fixed service intervals, driver experience, mechanic inspection, or a dashboard
warning lamp. Such methods can miss the gradual drift in vibration and temperature
that precedes a visible fault or a stored OBD-II code. The result is familiar: a
developing fault surfaces only after performance has dropped, a warning light has
come on, or the vehicle has already broken down.

Existing systems address parts of this problem but leave a gap for the present
context. OBD-II lets technicians and owners read ECU data and DTCs through a
standard interface, yet the standards target legislated emissions diagnostics and
standardised fault-code reporting [4]-[6]. That makes OBD-II useful for post-fault
and emissions checks, not for the low-cost, vibration-based early detection of
subtle mechanical wear before a code is ever stored.

IoT-based predictive maintenance has also been built for industrial machines.
Kanawaday and Sane, for instance, combined IoT sensor data with machine learning to
predict machine failures [9]. The value of the approach is clear, but its setting
is the factory floor, not the small petrol engines operated by individual owners,
taxi and ride-hailing drivers, and small fleets, where operating conditions, sensor
mounting, and maintenance routines differ sharply.

Vibration-based fault diagnosis is a mature field for rotating machinery and
powertrains. Gao, Cecati and Ding surveyed signal-based and model-based diagnosis
techniques [8], and Shah, Mittal and Lotwin review recent vibration-analysis
advances for automotive powertrains [11]. This work confirms that vibration carries
rich fault information. Yet most of it is presented as a diagnostic method or
research framework rather than a complete, low-cost IoT prototype that joins
engine-mounted sensing, real-time transmission, feature extraction, anomaly
scoring, dashboard visualisation, and user alerts.

Machine-learning models for anomaly detection, such as LSTM encoder-decoder and
autoencoder architectures, have proven effective across multi-sensor data [10].
They are promising but demanding. They need careful tuning, enough normal-operation
data, and a sound feature pipeline before they suit a working petrol-engine
monitor, and on their own they solve none of the hardware, communication, or
user-notification problems of a deployable system.

The gap this project fills is therefore concrete. No affordable, IoT-enabled
prototype exists specifically for petrol internal-combustion car engines that
combines physical sensing, feature extraction, unsupervised anomaly detection, live
dashboard visualisation, and user alerts in one system. Prior tools and studies
stop at fault-code reading, industrial machines, general vibration analysis, or
isolated machine-learning models, leaving no integrated, low-cost early-warning
system for everyday petrol cars.

### 1.3 Aim of the Study

The aim of this project is to design and develop an IoT-based intelligent
monitoring system that collects vibration and temperature data from a petrol car
engine and detects abnormal operating patterns through machine-learning-based
anomaly detection.

### 1.4 Specific Objectives

The specific objectives of the study are to:

1. Design the hardware architecture for a low-cost engine-monitoring prototype
   using an MPU6050 accelerometer, a DS18B20 temperature sensor, and an ESP32 (or
   Raspberry Pi) edge device.
2. Build a data-acquisition pipeline to collect vibration and temperature readings
   from a controlled petrol-engine test setup.
3. Implement preprocessing and feature-extraction methods, including noise
   filtering, time-window segmentation, root mean square (RMS), kurtosis,
   peak-to-peak amplitude, Fast Fourier Transform (FFT)-based spectral features,
   and temperature-trend features.
4. Develop and train an unsupervised anomaly-detection model, such as an Isolation
   Forest or an autoencoder, using data collected during normal engine operation.
5. Create a dashboard and alert mechanism for displaying real-time sensor readings,
   anomaly scores, and warning notifications.
6. Evaluate the prototype using metrics such as anomaly-detection accuracy,
   false-alarm rate, alert latency, and system response under simulated abnormal
   conditions.

### 1.5 Significance of the Project

The project matters on several fronts. For individual owners, taxi and ride-hailing
drivers, and small fleet operators in Ghana, it offers an affordable route to
continuous engine monitoring that does not wait for a service interval or a warning
lamp. Flagging early shifts in vibration and temperature gives users the chance to
act before a small problem grows into an expensive breakdown, and so reduces repair
bills, downtime, and lost income.

For the academic and technical community, the project shows in practice how low-cost
microcontroller hardware, edge sensing, IoT communication, digital signal
processing, and unsupervised machine learning fit together as one coherent engine
monitor. It closes the distance between scattered research contributions, such as
OBD-II fault-code reading, industrial predictive maintenance, general vibration
analysis, and standalone machine-learning models, and a single deployable,
affordable early-warning tool.

Finally, the work leaves a reusable foundation. Its documented data pipeline,
feature-extraction methods, and evaluation approach can be extended in later
research to new sensors, other vehicle types, or additional fault categories.

### 1.6 Scope and Delimitations of the Study

This project focuses on petrol internal-combustion car engines. Testing takes place
under controlled conditions, such as idle running and selected engine-speed ranges,
rather than across every road-driving scenario. Sensors are attached externally,
and the system does not modify the ECU, fuel system, ignition system, or any
safety-critical control component. The signals of interest are limited to
three-axis vibration and temperature. Anomaly detection is unsupervised and trained
mainly on normal-operation data, since labelled fault data is hard and unsafe to
gather from a live engine. The deliverable is a working prototype and an evaluation
report, not a commercial, automotive-certified diagnostic product.

### 1.7 Limitations of the Study

The study carries clear limitations. Because testing is controlled rather than
spread across real road conditions, the results may not generalise to every vehicle
or driving situation. The low-cost accelerometer also bounds the frequency content
that can be resolved. At an initial vibration sampling rate near 50 Hz,
high-frequency firing components can exceed the usable range and force the rate
higher during testing. Finally, with no large labelled fault dataset available, the
model is validated mainly against simulated abnormal conditions rather than a full
catalogue of real engine faults.

### 1.8 Organisation of the Study

The remainder of this dissertation is organised as follows. Chapter Two reviews the
literature on vehicle diagnostics, vibration-based fault diagnosis, IoT-based
predictive maintenance, and machine-learning anomaly detection, and locates this
work within it. Chapter Three sets out the methodology: the hardware design, the
data-acquisition pipeline, the preprocessing and feature-extraction methods, the
machine-learning strategy, and the dashboard and alert system. Chapter Four
presents the implementation and evaluates the prototype against the defined
metrics. Chapter Five draws the conclusions and recommends future work.

---

### References

[1] M. Okyere, "Ghana imports 100,000 cars annually, 90 percent of them used
cars," Zawya, 2023.

[2] A. J. Seniwoliba and A. M. Awuni, "Assessment of vehicle maintenance culture
and its cost-effectiveness: The case of the University for Development Studies,"
European Scientific Journal, vol. 19, no. 2, art. 18, 2023.

[3] C. E. Dunkerley, Improved Vehicle Maintenance Relationships: Country Report -
Ghana. London, U.K.: Department for International Development, 2003.

[4] Road Vehicles - Communication Between Vehicle and External Equipment for
Emissions-Related Diagnostics - Part 3: Diagnostic Connector and Related Electrical
Circuits: Specification and Use, ISO Standard 15031-3:2023, 2023.

[5] E/E Diagnostic Test Modes, SAE Standard J1979, 2012.

[6] Diagnostic Trouble Code Definitions, SAE Standard J2012, 2007.

[7] H. Math and R. Lienhart, "Transforming vehicle diagnostics: A multimodal
approach to error patterns prediction," arXiv preprint arXiv:2602.01109, 2026.

[8] Z. Gao, C. Cecati, and S. X. Ding, "A survey of fault diagnosis and
fault-tolerant techniques - Part I: Fault diagnosis with model-based and
signal-based approaches," IEEE Trans. Ind. Electron., vol. 62, no. 6, pp.
3757-3767, 2015.

[9] A. Kanawaday and A. Sane, "Machine learning for predictive maintenance of
industrial machines using IoT sensor data," in Proc. 2017 Int. Conf. Computing,
Communication, Control and Automation (ICCUBEA), 2017.

[10] P. Malhotra, A. Ramakrishnan, G. Anand, L. Vig, P. Agarwal, and G. Shroff,
"LSTM-based encoder-decoder for multi-sensor anomaly detection," arXiv preprint
arXiv:1607.00148, 2016.

[11] R. Shah, V. Mittal, and M. Lotwin, "Recent advances in vibration analysis for
predictive maintenance of modern automotive powertrains," Vibration, vol. 8, no. 4,
art. 68, 2025.
