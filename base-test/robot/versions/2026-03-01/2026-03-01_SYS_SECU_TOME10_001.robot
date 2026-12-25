*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME10_001
...    @requirements: ${exigences_cas_1}, ${exigences_cas_2}, SSS_TOME10_REQ_097, SSS_TOME10_REQ_049,
...    SSS_TOME10_REQ_069, SSS_TOME10_REQ_039, SSS_TOME10_REQ_006, SSS_TOME10_REQ_032,
...    SSS_TOME10_REQ_038, SSS_TOME10_REQ_064
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME10_REQ_032, SSS_TOME10_REQ_041, SSS_TOME10_REQ_031, SSS_TOME10_REQ_028, SSS_TOME10_REQ_039
${exigences_cas_2}    SSS_TOME10_REQ_076,SSS_TOME10_REQ_033,SSS_TOME10_REQ_109
${exigences_cas_3}    SSS_TOME10_REQ_069, SSS_TOME10_REQ_039, SSS_TOME10_REQ_006, SSS_TOME10_REQ_032

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Lancer le scénario nominal    requirements=${exigences_cas_1}
    Contrôler les journaux

Provoquer le cas dégradé 2
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur
    Lancer le scénario nominal    requirements=${exigences_cas_2}, SSS_TOME10_REQ_097, SSS_TOME10_REQ_049

Provoquer le cas dégradé 3
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_3}

Vérifier l'affichage de l'IHM 4
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé    requirements=SSS_TOME10_REQ_049, SSS_TOME10_REQ_038, SSS_TOME10_REQ_064, SSS_TOME10_REQ_097

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
