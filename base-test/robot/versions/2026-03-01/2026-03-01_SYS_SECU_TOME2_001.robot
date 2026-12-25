*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME2_001
...    @requirements: SSS_TOME2_REQ_090, SSS_TOME2_REQ_129, SSS_TOME2_REQ_008, SSS_TOME2_REQ_049,
...    SSS_TOME2_REQ_089, SSS_TOME2_REQ_117, SSS_TOME2_REQ_083, SSS_TOME2_REQ_116,
...    SSS_TOME2_REQ_039, SSS_TOME2_REQ_035, SSS_TOME2_REQ_021, ${exigences_cas_4}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_4}    SSS_TOME2_REQ_049, SSS_TOME2_REQ_089, SSS_TOME2_REQ_102

*** Test Cases ***
Lancer le scénario nominal 1
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME2_REQ_090, SSS_TOME2_REQ_129, SSS_TOME2_REQ_008, SSS_TOME2_REQ_049, SSS_TOME2_REQ_089    mode=nominal
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Rejouer la séquence opérateur 2
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    requirements=SSS_TOME2_REQ_117, SSS_TOME2_REQ_083, SSS_TOME2_REQ_116, SSS_TOME2_REQ_129
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME2_REQ_039,SSS_TOME2_REQ_035,SSS_TOME2_REQ_021,SSS_TOME2_REQ_116    timeout=30

Couper puis rétablir la liaison 4
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_4}
    Rejouer la séquence opérateur    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
