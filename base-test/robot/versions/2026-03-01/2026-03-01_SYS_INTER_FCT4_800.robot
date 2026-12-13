*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT4_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_FCT5_REQ_067 SSS_FCT5_REQ_065
${exigences_cas_5}    SSS_FCT5_REQ_065

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT5_REQ_046
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 2
    Documentation    @requirements: ${exigences_cas_2}
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_FCT5_REQ_050
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_FCT4_REQ_027
    ...    @author: C. Bernard
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 5
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_5} SSS_FCT5_REQ_046
    Lancer le scénario nominal
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
