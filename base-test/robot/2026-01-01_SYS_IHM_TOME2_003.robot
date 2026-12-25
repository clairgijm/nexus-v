*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME2_003
...    @author: P. Durand
...    @writingStatus: brouillon
...    @comment: à rejouer après chaque livraison
...    @requirements: SSS_TOME2_REQ_137, SSS_TOME2_REQ_109, SSS_TOME2_REQ_070, SSS_TOME2_REQ_119,
...    SSS_TOME2_REQ_136, SSS_TOME2_REQ_035, ${exigences_cas_4}, ${exigences_cas_5},
...    ${exigences_cas_6}, ${exigences_cas_8}, SSS_TOME2_REQ_032, SSS_TOME2_REQ_026
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${base_cas_3}    SSS_TOME2_REQ_136
${exigences_cas_3}    ${base_cas_3}
${exigences_cas_4}    SSS_TOME2_REQ_026
${exigences_cas_5}    SSS_TOME2_REQ_140
${exigences_cas_6}    SSS_TOME2_REQ_094
${exigences_cas_8}    SSS_TOME2_REQ_108

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME2_REQ_137,SSS_TOME2_REQ_109    timeout=30

Couper puis rétablir la liaison 2
    Couper puis rétablir la liaison    requirements=SSS_TOME2_REQ_070,SSS_TOME2_REQ_119    retries=3
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 3
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_3}, SSS_TOME2_REQ_035    retries=3

Lancer le scénario nominal 4
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé    requirements=${exigences_cas_4}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 5
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_5}    timeout=30

Provoquer le cas dégradé 6
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=${exigences_cas_6}

Provoquer le cas dégradé 7
    Contrôler les journaux    requirements=SSS_TOME2_REQ_035

Rejouer la séquence opérateur 8
    Contrôler les journaux    requirements=${exigences_cas_8}
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 9
    Rejouer la séquence opérateur    requirements=SSS_TOME2_REQ_032, SSS_TOME2_REQ_026, SSS_TOME2_REQ_109

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
