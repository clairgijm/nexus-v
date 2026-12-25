*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME6_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME6_REQ_026
${exigences_cas_6}    SSS_TOME6_REQ_037
${exigences_cas_10}    SSS_TOME6_REQ_131

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME6_REQ_012 SSS_TOME6_REQ_049
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 2
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_2}
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_TOME6_REQ_137
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME6_REQ_049
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Provoquer le cas dégradé

Rejouer la séquence opérateur 5
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME6_REQ_126
    ...    @writingStatus: brouillon
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_6}
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 7
    Documentation    @requirements: SSS_TOME6_REQ_095 SSS_TOME6_REQ_026
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 8
    Documentation    @requirements: SSS_TOME6_REQ_116
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: SSS_TOME6_REQ_016
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 10
    Documentation    @requirements: ${exigences_cas_10} SSS_TOME6_REQ_116
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
