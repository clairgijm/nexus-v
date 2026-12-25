*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME4_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_TOME4_REQ_097
${base_cas_10}    SSS_TOME4_REQ_100
${exigences_cas_10}    ${base_cas_10}

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME4_REQ_112 SSS_TOME4_REQ_093
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_TOME4_REQ_094 SSS_TOME4_REQ_112
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Contrôler les journaux 3
    Documentation    @requirements: SSS_TOME4_REQ_088
    Lancer le scénario nominal
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 4
    Documentation    @requirements: SSS_TOME4_REQ_122
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 5
    Documentation    @requirements: ${exigences_cas_5}
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Lancer le scénario nominal 6
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_TOME4_REQ_084
    Contrôler les journaux

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME4_REQ_085
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé

Contrôler les journaux 8
    Documentation    @requirements: SSS_TOME4_REQ_093 SSS_TOME4_REQ_084
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Contrôler les journaux

Provoquer le cas dégradé 9
    Documentation    @requirements: SSS_TOME4_REQ_118
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 10
    Documentation    @requirements: ${exigences_cas_10}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur
    Contrôler les journaux

Provoquer le cas dégradé 11
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME4_REQ_079
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
