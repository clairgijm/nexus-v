*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME8_003
...    @requirements: SSS_TOME8_REQ_116, SSS_TOME8_REQ_058, SSS_TOME8_REQ_019, SSS_TOME8_REQ_073,
...    ${exigences_cas_2}, SSS_TOME8_REQ_092, SSS_TOME8_REQ_039, SSS_TOME8_REQ_075,
...    SSS_TOME8_REQ_059, SSS_TOME8_REQ_061, SSS_TOME8_REQ_100
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${base_cas_1}    SSS_TOME8_REQ_116, SSS_TOME8_REQ_058
${exigences_cas_1}    ${base_cas_1}, SSS_TOME8_REQ_019,SSS_TOME8_REQ_073
${exigences_cas_2}    SSS_TOME8_REQ_046, SSS_TOME8_REQ_082, SSS_TOME8_REQ_123, SSS_TOME8_REQ_019, SSS_TOME8_REQ_116

*** Test Cases ***
Lancer le scénario nominal 1
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_1}    timeout=30

Lancer le scénario nominal 2
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2}
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 3
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    requirements=SSS_TOME8_REQ_092,SSS_TOME8_REQ_039,SSS_TOME8_REQ_075,SSS_TOME8_REQ_059,SSS_TOME8_REQ_073

Lancer le scénario nominal 4
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME8_REQ_059, SSS_TOME8_REQ_061, SSS_TOME8_REQ_100    timeout=30

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
