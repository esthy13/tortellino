<p align="left">
  <img src="docs/images/tortellino.png" alt="TORTELLINO logo" width="60" align="left" />
</p>

# TORTELLINO

### **T**ransport **O**ptimization and **R**oute **T**ransformation through **E**thical **L**enses for **I**nfrastructure and **N**etwork **O**rganization

An AI-assisted framework for public transport planning, route analysis, and decision support, leveraging Large Language Models and Retrieval-Augmented Generation to transform heterogeneous operational knowledge into actionable planning insights.

## Abstract

The introduction of Bologna's new tram network creates opportunities to reorganize existing bus services that partially overlap with future tram corridors. While reducing such overlap may improve network efficiency and reduce traffic in critical urban areas, it may also produce different social consequences depending on the values and objectives used to evaluate transportation policies.

This project investigates a set of alternative bus-route redesign strategies aimed at reducing bus–tram service duplication in central Bologna. Using an existing traffic simulation framework (https://github.com/gfiameni/bologna-tram-traffic), the project evaluates how different redesign choices affect traffic conditions across the urban network. The results are then interpreted through multiple ethical theories commonly used in discussions of AI governance and public policy.

Rather than seeking a single optimal solution, the project explores how alternative ethical frameworks may reach different conclusions when evaluating the same transportation intervention. The goal is to provide a transparent methodology for discussing trade-offs in AI-supported urban decision-making.

The project is intended as a decision-support study rather than an operational planning tool. The Bologna case study serves as a concrete example for examining how ethical principles can influence the evaluation of urban mobility policies.

---

## Research Question

How do different ethical frameworks evaluate bus-route redesign strategies aimed at reducing bus–tram service duplication, and how do these perspectives influence the assessment of traffic-related benefits and costs?

---

## Goals

The main goal of the project is to develop a reproducible methodology for evaluating public transport redesign strategies through both traffic simulation and ethical analysis.

More specifically, the project will:

- identify one or two bus routes with significant overlap with the future tram network;
- define a small number of realistic route redesign scenarios;
- evaluate the traffic impacts of these scenarios using the existing simulation framework;
- compare the scenarios under different ethical evaluation frameworks;
- discuss how different ethical perspectives may support different transportation policies.

---

## Methodology

### 1. Route Redesign Scenarios

Existing bus routes and planned tram lines will be analyzed to identify corridors with substantial service overlap. One or two candidate routes will be selected and a limited set of alternative redesign strategies will be defined.

Examples may include:

- partial route truncation;
- route deviation around tram corridors;
- selective removal of overlapping segments.

A baseline configuration representing the current network will be used as a reference for comparison.

---

### 2. Traffic Impact Analysis

Each scenario will be evaluated using the existing traffic simulation framework.

The analysis may include:

- changes in vehicle flows;
- congestion levels on major roads;
- traffic redistribution effects;
- potential spillover effects on surrounding areas.

The objective is to quantify the benefits and disadvantages associated with different route redesign strategies and to understand how these impacts are distributed across the transportation network.

---

### 3. Ethical Evaluation

The traffic simulation results will be interpreted through multiple ethical frameworks commonly discussed in AI ethics, public policy, and distributive justice.

#### Utilitarian Perspective

Under a utilitarian perspective, scenarios will be evaluated according to their overall contribution to collective welfare.

Possible criteria include:

- total congestion reduction;
- aggregate travel-time improvements;
- overall network efficiency gains.

A scenario may be considered preferable if it maximizes total societal benefit, even when some users or areas experience negative effects.

#### Egalitarian Perspective

Under an egalitarian perspective, the focus shifts from aggregate benefit to the distribution of benefits and burdens.

The analysis will examine whether:

- congestion reductions are distributed evenly;
- negative impacts are concentrated in particular areas;
- benefits are shared equally across the city.

#### Rawlsian Justice Perspective

Drawing on Rawls' theory of justice, the evaluation will focus on the users, neighborhoods, or network segments most negatively affected by each intervention.

Particular attention will be given to understanding whether the least advantaged stakeholders improve or deteriorate under each scenario.

#### Sufficientarian Perspective

Under sufficientarianism, the objective is not perfect equality but ensuring that all stakeholders remain above an acceptable minimum threshold.

In this context, the analysis will examine whether traffic conditions remain within acceptable levels across all affected parts of the network and whether any area experiences disproportionate deterioration.

---

## Expected Deliverables

### Deliverable 1: Scenario Evaluation Framework

A documented methodology for evaluating bus-route redesign strategies using traffic simulation results and ethical evaluation criteria.

### Deliverable 2: Comparative Analysis

Maps, tables, and visualizations comparing alternative scenarios under different ethical frameworks.

### Deliverable 3: Final Report

A report describing:

- the methodology;
- the analyzed scenarios;
- the traffic simulation results;
- the ethical evaluation;
- assumptions and limitations;
- implications for AI-supported urban mobility planning.

---

## Optional Extensions

If time permits, the project may additionally explore:

- accessibility analysis using transit coverage and journey-based indicators;
- sensitivity analyses under different tram service frequencies;
- explainability techniques for scenario recommendation;
- additional theories of distributive justice;
- transferability of the methodology to other urban mobility contexts.

These extensions are not required for the successful completion of the project and will only be pursued if sufficient time and data are available.
