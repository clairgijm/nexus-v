*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME9_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_8}    SSS_TOME9_REQ_144
${exigences_cas_9}    SSS_TOME9_REQ_126
${exigences_cas_10}    SSS_TOME9_REQ_146
${exigences_cas_11}    SSS_TOME9_REQ_137

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_TOME9_REQ_045 SSS_TOME9_REQ_025
    Rejouer la séquence opérateur

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_TOME9_REQ_109 SSS_TOME9_REQ_120
    ...    @author: P. Durand
    ...    @writingStatus: validé
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_TOME9_REQ_102 SSS_TOME9_REQ_135
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_TOME9_REQ_038 SSS_TOME9_REQ_036 SSS_TOME9_REQ_102
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_TOME9_REQ_068
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 6
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME9_REQ_061 SSS_TOME9_REQ_068
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 7
    Documentation    @requirements: SSS_TOME9_REQ_054
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 8
    Documentation    @requirements: ${exigences_cas_8}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal

Lancer le scénario nominal 9
    Documentation    @requirements: ${exigences_cas_9}
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 10
    Documentation    @requirements: ${exigences_cas_10}
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur
    Contrôler les journaux
    Contrôler les journaux

Lancer le scénario nominal 11
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_11} SSS_TOME9_REQ_036 SSS_TOME9_REQ_126
    Lancer le scénario nominal
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
