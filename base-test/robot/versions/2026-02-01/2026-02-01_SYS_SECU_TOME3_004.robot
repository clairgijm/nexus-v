*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME3_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME3_REQ_102
${exigences_cas_3}    SSS_TOME3_REQ_114
${exigences_cas_5}    SSS_TOME3_REQ_081
${exigences_cas_7}    SSS_TOME3_REQ_123
${exigences_cas_8}    SSS_TOME3_REQ_090
${exigences_cas_10}    SSS_TOME3_REQ_039
${exigences_cas_13}    SSS_TOME3_REQ_037

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: ${exigences_cas_1}
    Lancer le scénario nominal

Lancer le scénario nominal 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME3_REQ_078
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @requirements: ${exigences_cas_3}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 4
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME3_REQ_128 SSS_TOME3_REQ_047
    Vérifier l'affichage de l'IHM

Contrôler les journaux 5
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: relu
    Contrôler les journaux

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: SSS_TOME3_REQ_024 SSS_TOME3_REQ_081
    Lancer le scénario nominal
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 7
    Documentation    @requirements: ${exigences_cas_7}
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Couper puis rétablir la liaison 9
    Documentation    @requirements: SSS_TOME3_REQ_031
    Contrôler les journaux
    Contrôler les journaux
    Contrôler les journaux

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Contrôler les journaux 11
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME3_REQ_074 SSS_TOME3_REQ_039
    ...    @writingStatus: en cours
    Contrôler les journaux
    Lancer le scénario nominal

Couper puis rétablir la liaison 12
    Documentation    @requirements: SSS_TOME3_REQ_096
    ...    @author: L. Petit
    ...    @writingStatus: validé
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 13
    Documentation    @requirements: ${exigences_cas_13}
    ...    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 14
    Documentation    @requirements: SSS_TOME3_REQ_130 SSS_TOME3_REQ_078
    Contrôler les journaux
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 15
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME3_REQ_047
    ...    @writingStatus: en cours
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 16
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME3_REQ_061 SSS_TOME3_REQ_031
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
