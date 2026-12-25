*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME4_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME4_REQ_024
${base_cas_4}    SSS_TOME4_REQ_116
${exigences_cas_4}    ${base_cas_4}

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_1}
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Contrôler les journaux 2
    Documentation    @requirements: SSS_TOME4_REQ_012
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Lancer le scénario nominal 3
    Documentation    @requirements: SSS_TOME4_REQ_096
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 4
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_4}
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_TOME4_REQ_079 SSS_TOME4_REQ_096
    Provoquer le cas dégradé

Rejouer la séquence opérateur 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME4_REQ_037
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME4_REQ_039
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 8
    Documentation    @requirements: SSS_TOME4_REQ_031
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 9
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME4_REQ_029 SSS_TOME4_REQ_043
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Lancer le scénario nominal

Lancer le scénario nominal 10
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME4_REQ_054
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Lancer le scénario nominal 11
    Documentation    @requirements: SSS_TOME4_REQ_061 SSS_TOME4_REQ_031
    Rejouer la séquence opérateur

Lancer le scénario nominal 12
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME4_REQ_043 SSS_TOME4_REQ_061
    ...    @comment: cas limite
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
