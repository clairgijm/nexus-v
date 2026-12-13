*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT9_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_FCT9_REQ_017
${exigences_cas_2}    SSS_FCT9_REQ_053
${exigences_cas_4}    SSS_FCT9_REQ_126
${base_cas_5}    SSS_FCT9_REQ_093
${exigences_cas_5}    ${base_cas_5}
${exigences_cas_6}    SSS_FCT9_REQ_076
${exigences_cas_7}    SSS_FCT9_REQ_112
${exigences_cas_9}    SSS_FCT9_REQ_085
${exigences_cas_13}    SSS_FCT9_REQ_024

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_2} SSS_FCT9_REQ_024
    ...    @writingStatus: brouillon
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux
    Lancer le scénario nominal

Contrôler les journaux 3
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT9_REQ_082 SSS_FCT9_REQ_016
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 4
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_4}
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: C. Bernard
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: ${exigences_cas_7}
    Couper puis rétablir la liaison

Provoquer le cas dégradé 8
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT9_REQ_007
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 9
    Documentation    @requirements: ${exigences_cas_9}
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Contrôler les journaux 10
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_079 SSS_FCT9_REQ_007
    ...    @comment: cas limite
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé

Rejouer la séquence opérateur 11
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT9_REQ_016
    ...    @writingStatus: relu
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 12
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT9_REQ_065
    Couper puis rétablir la liaison
    Contrôler les journaux

Contrôler les journaux 13
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_13} SSS_FCT9_REQ_126
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
