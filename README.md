# OpenStep-AAT 📡

![Status](https://img.shields.io/badge/Hardware-Ready-brightgreen)
![Status](https://img.shields.io/badge/Firmware-WIP-orange)
![Cost](https://img.shields.io/badge/BOM-%3C%20%E2%82%AC100-blue)
![MCU](https://img.shields.io/badge/MCU-STM32F103%20%7C%20ESP32--C6-blueviolet)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

**[English](#english) | [中文](#中文)**

> ![Project Preview](./docs/images/preview.jpg)
> *(Replace with a photo or 3D render of your assembled AAT gimbal)*

---

<a name="english"></a>
## 🇬🇧 English

### Overview
**OpenStep-AAT** is an open-source, low-cost (under €100) Automatic Antenna Tracker (AAT) gimbal designed for FPV and long-range UAVs. Built primarily with 3D-printed parts and a few standard metal hardware components, it uses NEMA 17 / NEMA 23 stepper motors to deliver high torque and precise tracking for heavy directional antennas.

Unlike traditional DIY trackers that require tedious manual compass calibration or expensive slip rings, OpenStep-AAT features **onboard GPS & magnetometer for automatic North alignment** and an **intelligent cable-untangling (auto-unwind) algorithm**.

###  Key Features
* **Ultra-Low Cost:** Total BOM under **€100**, relying mostly on 3D-printed parts and off-the-shelf fasteners/bearings.
* **High-Torque Stepper Drive:** Supports **NEMA 17 (42)** and **NEMA 23 (57)** stepper motors, easily handling heavy patch/helical antennas or dual-receiver setups.
* **Flexible MCU Options:** Designed to run on either **STM32 (STM32F103C8T6)** or **ESP32-C6**.
* **Zero Manual Alignment:** Integrated **GPS + Magnetometer** automatically determines the tracker's coordinates and true North upon boot—no manual pointing required.
* **Smart Auto-Unwind:** Uses a limited yaw rotation range (no slip ring needed) paired with an automatic untangling routine to prevent cable twisting during 360° flights.
* **Multi-Protocol Telemetry:** Native support for **MAVLink**, **ExpressLRS (ELRS)**, and **FM30** telemetry links.

###  Hardware Specifications
| Component | Specification |
| :--- | :--- |
| **Controller** | STM32F103C8T6 / ESP32-C6 |
| **Motors** | NEMA 17 (42) & NEMA 23 (57) Stepper Motors |
| **Positioning** | Onboard GPS + Magnetometer (Compass) |
| **Supported Protocols** | MAVLink, ELRS, FM30 Telemetry |
| **Structure** | 3D-Printed Parts + Standard Metal Hardware |
| **Estimated Cost** | < €100 |

###  Project Status & Roadmap
- [x] Mechanical design & 3D-printable files (`.STL` / `.STEP`) — **Completed!**
- [ ] Firmware development (STM32 / ESP32-C6) — *In Progress*
- [ ] Wiring diagram & full BOM spreadsheet
- [ ] Field flight test & demo video

###  Repository Structure
```text
├── 3D_Models/      # STL & STEP files ready for 3D printing (Completed)
├── Firmware/       # STM32 & ESP32-C6 source code (WIP)
├── Hardware/       # Wiring diagrams, schematics & BOM (Coming soon)
└── docs/           # Assembly guide & media
```

###  Contributing & License
Pull requests, issues, and hardware improvement suggestions are very welcome!  
This project is released under the **MIT License** *(or update to GPL-3.0 / CC-BY-SA as preferred)*.

---

<a name="中文"></a>
## 🇨🇳 中文

### 项目简介
**OpenStep-AAT** 是一款面向 FPV 远航与开源无人机的低成本自动天线追踪云台（AAT），整机 BOM 成本控制在 **100 欧元以内**。结构以 3D 打印件为主，搭配少量标准金属件，采用 42/57 步进电机驱动，兼顾高扭矩与高精度，可轻松承载较重的定向天线。

针对传统 DIY 追踪云台“架设麻烦、需要手动对北、滑环贵或容易缠线”的痛点，本项目集成了 **自带 GPS 与磁力计自动对北** 以及 **有限角度自动解套** 功能，真正做到开箱即用。

###  核心特性
* **极致性价比：** 总成本约 **100 欧元以内**，主体采用 3D 打印，仅需少量常见金属标准件。
* **大扭矩步进驱动：** 支持 **42（NEMA 17）** 与 **57（NEMA 23）** 步进电机，稳固支撑高增益平板/螺旋天线。
* **双主控兼容：** 支持 **STM32（如 STM32F103C8T6）** 或 **ESP32-C6** 主控方案。
* **免手动对北：** 板载 **GPS + 磁力计**，开机自动获取云台自身经纬度与正北方向，无需人工校准朝向。
* **自动解套防缠线：** 无需昂贵导电滑环，采用有限旋转角度设计，结合软件自动解套逻辑，跨界飞行不断连、不绞线。
* **多协议数传支持：** 兼容 **MAVLink**、**ELRS** 以及 **FM30** 数传协议。

###  硬件参数一览
| 模块 | 规格说明 |
| :--- | :--- |
| **主控芯片** | STM32F103C8T6 / ESP32-C6 |
| **驱动电机** | 42（NEMA 17）& 57（NEMA 23）步进电机 |
| **自定位模块** | 板载 GPS + 磁力计（自动对北） |
| **支持协议** | MAVLink / ELRS / FM30 数传 |
| **机械结构** | 3D 打印件 + 少量金属标准件 |
| **预估成本** | 约 €100 以内 |

###  开发进度
- [x] 机械结构设计与 3D 打印文件（`.STL` / `.STEP`）—— **已全部完成**
- [ ] STM32 / ESP32-C6 固件源码开发 —— *编写中*
- [ ] 完整 BOM 物料清单与接线图
- [ ] 外场实飞追踪测试视频

###  目录结构
```text
├── 3D_Models/      # 3D 打印模型文件（已完成，可直接打印）
├── Firmware/       # STM32 与 ESP32-C6 源码（开发中）
├── Hardware/       # 接线图、原理图与 BOM 清单（待补充）
└── docs/           # 组装教程与实拍图
```

###  参与贡献与开源协议
欢迎提交 Issue、PR 或分享你的打印与改装方案！  
本项目采用 **MIT 开源协议**（如需商业限制，可替换为 GPL-3.0 或 CC BY-NC-SA）。
